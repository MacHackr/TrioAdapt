// Standalone synthetic state-distribution test. No therapy model or command implementation is included.
import Foundation

enum TrioAdapt {}

@main enum RegimeStateParity {
    enum Failure: Error {
        case arguments
        case input
    }

    static func main() throws {
        guard CommandLine.arguments.count == 4, let n = Int(CommandLine.arguments[1]), n > 0, n <= 400,
              let periods = Int(CommandLine.arguments[2]), (1 ... 192).contains(periods),
              let method = TrioAdapt.RegimePosterior.Method(rawValue: CommandLine.arguments[3]),
              let origin = TrioAdapt.RegimePosterior(.selected, method: method)
        else { throw Failure.arguments }
        let bytes = FileHandle.standardInput.readDataToEndOfFile()
        let stride = 13
        guard bytes.count == (11 + n * periods * stride) * MemoryLayout<Int64>.size else { throw Failure.input }
        var result = [Double]()
        result.reserveCapacity(73 * n * periods)
        try bytes.withUnsafeBytes { (raw: UnsafeRawBufferPointer) in
            func field(_ i: Int) -> Int64 {
                let v = raw.loadUnaligned(fromByteOffset: i * MemoryLayout<Int64>.size, as: Int64.self)
                return Int64(littleEndian: v)
            }
            let prior = (0 ..< 11).map(field)
            for i in 0 ..< n {
                var state = origin
                for t in 0 ..< periods {
                    let pos = 11 + (i * periods + t) * stride
                    let count = Int(field(pos))
                    let change = Double(field(pos + 1)) / 100_000_000
                    let logits = count >= 8 ? (2 ..< stride).map { field(pos + $0) } : nil
                    try state.observe(logits: logits, count: count, prior: prior, edit: change)
                    let summary = state.estimate
                    result.append(contentsOf: state.mass)
                    result.append(contentsOf: [
                        summary.bias, summary.change, summary.spread, summary.down, summary.neutral, summary.up,
                        summary.brief, summary.sustained
                    ])
                }
            }
        }
        let packed = result.map(\.bitPattern.littleEndian)
        let payload = packed.withUnsafeBytes { Data($0) }
        try FileHandle.standardOutput.write(contentsOf: payload)
    }
}
