import Foundation
import Trio

do {
    try TrioAdaptPooling.writeRun(arguments: Array(CommandLine.arguments.dropFirst()))
} catch {
    FileHandle.standardError.write(Data("trio-pool: \(error)\n".utf8))
    exit(1)
}
