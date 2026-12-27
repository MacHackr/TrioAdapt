// Standalone check with only the TA-10 integer evidence code and its generated coefficients.
// The input is a verified matrix of 25 synthetic features followed by 11 expected class values.
import Foundation

enum TrioAdapt {}

@main enum RegimeParity {
    enum Failure: Error {
        case arguments
        case length
        case model
        case input
        case different(row: Int, column: Int)
    }

    static func main() throws {
        guard CommandLine.arguments.count == 2, let count = Int(CommandLine.arguments[1]),
              (1 ... 1_000_000).contains(count) else { throw Failure.arguments }
        guard let classifier = TrioAdapt.RegimeEvidence.learned else { throw Failure.model }
        let bytes = FileHandle.standardInput.readDataToEndOfFile()
        let stride = 36 * MemoryLayout<Int32>.size
        guard bytes.count == stride * count else { throw Failure.length }
        try bytes.withUnsafeBytes { (raw: UnsafeRawBufferPointer) in
            var features = Array(repeating: 0, count: 25)
            for row in 0 ..< count {
                func field(_ column: Int) -> Int {
                    let offset = stride * row + column * MemoryLayout<Int32>.size
                    let value = raw.loadUnaligned(fromByteOffset: offset, as: Int32.self)
                    return Int(Int32(littleEndian: value))
                }
                for j in features.indices { features[j] = field(j) }
                guard let outputs = classifier.logits(features), outputs.count == 11 else { throw Failure.input }
                for i in outputs.indices where outputs[i] != Int64(field(25 + i)) {
                    throw Failure.different(row: row, column: i)
                }
            }
        }
        print("Verified", count, "observations,", count * 11, "integer logits.")
    }
}
