import Foundation
import Trio

do {
    let arguments = Array(CommandLine.arguments.dropFirst())
    if arguments.first == "defer" {
        try TrioAdaptDeferralStudy.writeRun(arguments: Array(arguments.dropFirst()))
    } else if arguments.first == "sensitivity" {
        try TrioAdaptSensitivityStudy.writeRun(arguments: Array(arguments.dropFirst()))
    } else {
        try TrioAdaptStudy.writeRun(arguments: arguments)
    }
} catch {
    let report = "trio-study: \(error)\n"
    FileHandle.standardError.write(Data(report.utf8))
    exit(1)
}
