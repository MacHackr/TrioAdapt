import Foundation

extension TrioAdapt {
    /// Compare only the numbers carried in a synthetic display pack, including CGM gaps.
    /// No equivalence claim is made for unobserved internals or platform-specific calculations.
    struct ReferenceAudit: Equatable, Sendable {
        private(set) var firstStep: Int?
        private(set) var changedReadings = 0
        private(set) var changedCoverage = 0
        private(set) var largestDifference = 0
        private(set) var changedFactors = 0
        private(set) var differentRange = 0
        private(set) var differentLow = 0
        private(set) var differentVeryLow = 0
        let comparedModel: Bool
        private(set) var changedModel = 0
        let changedBaseline: Bool
        let editDifference: Int
        let archived: Readout.Summary
        let local: Readout.Summary

        var matches: Bool {
            !changedBaseline && firstStep == nil && local.rescues == archived.rescues
        }

        init(archived earlier: Readout, local current: Readout) {
            archived = earlier.summary
            local = current.summary
            changedBaseline = earlier.preFactor != current.preFactor
            comparedModel = earlier.modelZones != nil && current.modelZones != nil
            let dates = Set(earlier.edits).symmetricDifference(current.edits)
            editDifference = dates.count
            for i in earlier.cgm.indices {
                let x = earlier.cgm[i]
                let y = current.cgm[i]
                let factor = earlier.factors[i] != current.factors[i]
                if factor { changedFactors += 1 }
                let differentZone = comparedModel && earlier.modelZones?.points[i] != current.modelZones?.points[i]
                if differentZone { changedModel += 1 }
                guard x != y || factor || differentZone || dates.contains(i) else { continue }
                if firstStep == nil { firstStep = i }
                guard x != y else { continue }
                guard let x, let y else {
                    changedCoverage += 1
                    continue
                }
                changedReadings += 1
                largestDifference = max(largestDifference, abs(x - y))
                if (70 ... 180).contains(x) != (70 ... 180).contains(y) { differentRange += 1 }
                if (x < 70) != (y < 70) { differentLow += 1 }
                if (x < 54) != (y < 54) { differentVeryLow += 1 }
            }
        }
    }

    /// Keep the original display projection across repeated local calculations of the same selection.
    /// This type is owned only by the comparison screen. A new selection resets it in one step.
    struct ReferenceDisplay: Sendable {
        private var archive: Readout?
        private(set) var visible: Readout?
        private(set) var audit: ReferenceAudit?
        private(set) var fromArchive = false

        mutating func receive(_ readout: Readout, archived: Bool) {
            visible = readout
            fromArchive = archived
            if archived {
                archive = readout
                audit = nil
            } else {
                audit = archive.map { ReferenceAudit(archived: $0, local: readout) }
            }
        }
    }
}
