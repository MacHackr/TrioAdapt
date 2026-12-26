import Foundation
import Trio

do {
    try TrioAdaptStudy.writeRun(arguments: Array(CommandLine.arguments.dropFirst()))
} catch {
    let report = "trio-study: \(error)\n"
    FileHandle.standardError.write(Data(report.utf8))
    exit(1)
}
