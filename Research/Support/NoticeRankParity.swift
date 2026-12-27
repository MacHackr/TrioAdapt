// Standalone synthetic parity test. Compile only with NoticeInput.swift and the generated NoticeRanks.swift.
import Foundation

enum TrioAdapt {
    static let hour = 12
    enum Metabolism {
        enum Failure: Error { case invalidInput }
    }
}

@main enum NoticeRankParity {
    enum Failure: Error { case columns, inputs, rankings, count }

    static func main() throws {
        let model = TrioAdapt.NoticeModel.selected
        var n = 0
        while let line = readLine() {
            let fields = try line.split(separator: ",", omittingEmptySubsequences: false).map { part -> Int in
                guard let value = Int(part) else { throw Failure.columns }
                return value
            }
            guard fields.count == 264, (0 ... 1).contains(fields[0]) else { throw Failure.columns }
            let readings: [Int?] = fields[1 ... 216].map { $0 == -1 ? nil : $0 }
            let input = try TrioAdapt.NoticeInput(readings, locked: fields[0] == 1)
            guard input.features == Array(fields[217 ... 260]) else { throw Failure.inputs }
            guard try model.up.value(input) == Int64(fields[261]),
                  try model.down.value(input) == Int64(fields[262]),
                  try model.invite(input) ? fields[263] == 1 : fields[263] == 0
            else { throw Failure.rankings }
            n += 1
        }
        guard n == 25200 else { throw Failure.count }
        print("Verified \(n) synthetic days, \(44 * n) features, \(2 * n) integer ranks and \(n) invitations.")
    }
}
