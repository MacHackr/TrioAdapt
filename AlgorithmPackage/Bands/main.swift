import Foundation
import Trio

do {
    try TrioAdaptBands.writeRun(arguments: Array(CommandLine.arguments.dropFirst()))
} catch {
    FileHandle.standardError.write(Data("trio-bands: \(error)\n".utf8))
    exit(1)
}
