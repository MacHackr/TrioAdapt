import Foundation

extension TrioAdapt {
    /// Local, deterministic exercises of the device timing contract. Each example owns a
    /// new BenchLink and an artificial clock. It cannot reach a shared session or driver.
    enum BenchDiagnostic {
        enum Example: String, CaseIterable, Sendable {
            case regular
            case fast
            case inFlight
            case alternating
            case duplicate
            case restart
            case absent
            case cached
            case repeated
            case future
            case uncertain
            case old
            case timeout
            case aged
            case silent
            case changed
            case clock

            fileprivate var expected: Expected {
                switch self {
                case .alternating,
                     .regular: return Expected(ticks: 3)
                case .fast: return Expected(ticks: 2, ignored: 4)
                case .inFlight: return Expected(ticks: 1, ignored: 1)
                case .duplicate,
                     .restart: return Expected(ticks: 1)
                case .absent: return Expected(.pump, .missing)
                case .cached: return Expected(.pump, .cached)
                case .repeated: return Expected(.pump, .repeated, ticks: 1)
                case .future: return Expected(.pump, .future)
                case .uncertain: return Expected(.pump, .uncertain)
                case .old: return Expected(.pump, .tooOld)
                case .timeout: return Expected(.expired, nil)
                case .aged: return Expected(.expired, .current)
                case .silent: return Expected(.expired, .current, ticks: 2)
                case .changed: return Expected(.changed, .current, ticks: 1)
                case .clock: return Expected(.clock, nil)
                }
            }
        }

        fileprivate struct Expected {
            let ticks: Int
            let ignored: Int
            let fault: BenchLink.Fault?
            let confirmation: BenchLink.Confirmation?

            init(
                _ fault: BenchLink.Fault? = nil, _ confirmation: BenchLink.Confirmation? = .current,
                ticks: Int = 0, ignored: Int = 0
            ) {
                self.fault = fault
                self.confirmation = confirmation
                self.ticks = ticks
                self.ignored = ignored
            }

            func matches(_ s: BenchLink.Status) -> Bool {
                s.phase == (fault == nil ? .running : .stopped) && s.ticks == ticks &&
                    s.fault == fault && s.confirmation == confirmation && s.ignored == ignored
            }
        }

        enum Action: Sendable { case begin, input, request, reply, oldReply, loop, wait }

        struct Step: Equatable, Sendable {
            let second: Int
            let action: Action
            let status: BenchLink.Status
            let window: BenchLink.Window?
        }

        struct Result: Equatable, Sendable {
            let example: Example
            let steps: [Step]
            let passed: Bool
            var expectedTicks: Int { example.expected.ticks }
            var expectedStop: Bool { example.expected.fault != nil }
        }

        private struct Playback {
            private var link = BenchLink()
            private let zero = Date(timeIntervalSince1970: 1_767_220_000)
            private(set) var steps: [Step] = []
            private(set) var valid = true

            func time(_ t: Int) -> Date { zero.addingTimeInterval(Double(t)) }

            private mutating func record(_ t: Int, _ action: Action) {
                if let last = steps.last, t < last.second { valid = false }
                // Inspect a copy. Reading the trace cannot act as an extra timer event.
                var preview = link
                let snapshot = preview.snapshot(at: time(t))
                if snapshot.status != link.status { valid = false }
                steps.append(Step(second: t, action: action, status: link.status, window: snapshot.window))
            }

            mutating func begin(_ t: Int) {
                link.begin(at: time(t))
                record(t, .begin)
            }

            mutating func sample(_ t: Int, age: Int = 1, source: BenchLink.Source = .simulator) {
                guard let token = link.intake(from: source) else {
                    valid = false
                    return
                }
                link.receive(token, value: 110, measured: time(t - age), now: time(t))
                record(t, .input)
            }

            mutating func request(_ t: Int) -> BenchLink.Probe? {
                let probe = link.request(at: time(t))
                if probe == nil { valid = false }
                record(t, .request)
                return probe
            }

            mutating func confirm(
                _ token: BenchLink.Probe?, _ t: Int, sync: Int?, reliable: Bool = true, replay: Bool = false
            ) {
                guard let token else {
                    valid = false
                    return
                }
                let previous = link.status
                link.confirm(token, endpoint: .simulator, synchronized: sync.map(time), reliable: reliable, now: time(t))
                if replay, link.status != previous { valid = false }
                record(t, replay ? .oldReply : .reply)
            }

            mutating func advance(_ ticket: BenchLink.Probe?, _ t: Int) {
                guard let ticket else {
                    valid = false
                    return
                }
                link.advance(ticket, at: time(t))
                record(t, .loop)
            }

            mutating func wait(_ t: Int) {
                link.expire(at: time(t))
                record(t, .wait)
            }

            @discardableResult mutating func cycle(_ t: Int, age: Int = 1, latency: Int = 2) -> BenchLink.Probe? {
                sample(t + age, age: age)
                let receipt = request(t + age)
                let end = t + age + latency
                confirm(receipt, end, sync: end)
                advance(receipt, end)
                return receipt
            }
        }

        static func exercise(_ example: Example) -> Result {
            var p = Playback()
            p.begin(0)
            switch example {
            case .regular:
                for t in [0, 300, 600] { p.cycle(t) }
            case .fast:
                p.cycle(0)
                for t in [61, 121, 181, 241] { p.sample(t) }
                p.cycle(300)
            case .inFlight:
                p.sample(30, age: 30)
                let ticket = p.request(31)
                p.sample(61)
                p.confirm(ticket, 64, sync: 63)
                p.advance(ticket, 65)
            case .alternating:
                p.cycle(0)
                p.cycle(255)
                p.cycle(645, age: 115, latency: 5)
            case .duplicate:
                let old = p.cycle(0)
                p.confirm(old, 4, sync: 4, replay: true)
                p.advance(old, 5)
            case .restart:
                p.sample(1)
                let old = p.request(1)
                p.begin(10)
                p.sample(21)
                let fresh = p.request(21)
                p.confirm(old, 22, sync: 22, replay: true)
                p.advance(old, 22)
                p.confirm(fresh, 23, sync: 23)
                p.advance(fresh, 24)
            case .absent,
                 .cached,
                 .future,
                 .old,
                 .uncertain:
                p.sample(21)
                let request = p.request(21)
                var sync: Int? = 22
                if example == .absent { sync = nil }
                if example == .cached { sync = 19 }
                if example == .future { sync = 23 }
                if example == .old { sync = -110 }
                p.confirm(request, 22, sync: sync, reliable: example != .uncertain)
                p.advance(request, 23)
            case .repeated:
                p.cycle(0)
                p.sample(301)
                let request = p.request(301)
                p.confirm(request, 302, sync: 3)
                p.advance(request, 303)
            case .timeout:
                p.sample(1)
                let request = p.request(1)
                p.wait(61)
                p.confirm(request, 62, sync: 62)
                p.advance(request, 62)
            case .aged:
                p.sample(110, age: 110)
                let request = p.request(111)
                p.confirm(request, 113, sync: 112)
                p.wait(120)
                p.advance(request, 121)
            case .silent:
                p.cycle(0)
                p.cycle(345)
                p.wait(765)
                p.wait(766)
            case .changed:
                p.cycle(0)
                p.sample(301, source: .plugin)
            case .clock:
                p.sample(1, age: -1)
            }
            let passed = p.valid && p.steps.last.map { example.expected.matches($0.status) } == true
            return Result(example: example, steps: p.steps, passed: passed)
        }

        static func run() -> [Result] {
            Example.allCases.map(exercise)
        }
    }
}
