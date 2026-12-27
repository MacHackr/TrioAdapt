import SwiftUI

/// The two runs here both use the original controller. Never compare a learned arm to its own archive.
struct AdaptReferenceAudit: View {
    let report: TrioAdapt.ReferenceAudit
    let startMinute: Int

    private var summary: String {
        if report.matches {
            return "Die angezeigten Werte des lokalen Trio-Laufs stimmen mit dem Archiv überein."
        }
        return "Der lokale Trio-Lauf weicht vom Archiv ab. Die Kurve zeigt das Ergebnis dieses iPhones."
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label(summary, systemImage: report.matches ? "checkmark.circle" : "exclamationmark.triangle")
                .font(.subheadline.weight(.medium))
                .fixedSize(horizontal: false, vertical: true)
            if !report.matches {
                DisclosureGroup("Abweichungen ansehen") {
                    AdaptReferenceDifferences(report: report, startMinute: startMinute)
                }
                .font(.subheadline)
            }
            Text(
                report.comparedModel
                    ?
                    "Geprüft sind auch die vier Modellplasma-Bereiche je Takt. Genaue Modellwerte können innerhalb dieser Bereiche abweichen."
                    :
                    "Die Modellplasma-Bereiche konnten nicht verglichen werden. Die Prüfung umfasst nur die gemeinsamen Anzeigedaten."
            )
            .foregroundStyle(.secondary)
            .font(.footnote)
            .fixedSize(horizontal: false, vertical: true)
        }
        .accessibilityIdentifier("trioadapt.archiveCheck")
    }
}

struct AdaptReferenceDifferences: View {
    let report: TrioAdapt.ReferenceAudit
    let startMinute: Int
    @Environment(\.dynamicTypeSize) private var size

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if report.changedBaseline {
                Text("Schon der Bezugsfaktor aus dem Einlauf ist unterschiedlich.")
            }
            if let step = report.firstStep {
                let frame = TrioAdapt.DisplayDay(step / TrioAdapt.day, startMinute: startMinute)
                let time = frame.clock(at: step % TrioAdapt.day * 5)
                row("Erster abweichender Zeitpunkt", "Tag \(frame.number + 1) · \(time)")
            }
            row("Messwert nur in einem Lauf", "\(report.changedCoverage)")
            row("Verschiedene Messwerte", "\(report.changedReadings)")
            if report.changedReadings > 0 {
                row("Größte Differenz", "\(report.largestDifference) mg/dl")
            }
            Divider()
            Text("Anzahl der Zeitpunkte mit unterschiedlicher Zuordnung. Beide Läufe müssen einen Messwert haben.")
                .foregroundStyle(.secondary)
            row("Im Zielbereich von 70 bis 180 mg/dl", "\(report.differentRange)")
            row("Unter 70 mg/dl", "\(report.differentLow)")
            row("Unter 54 mg/dl", "\(report.differentVeryLow)")
            Divider()
            if report.comparedModel {
                row("Abweichender Modellplasma-Bereich", "\(report.changedModel)")
            }
            row("Abweichende Faktorwerte", "\(report.changedFactors)")
            row("Profiländerung nur in einem Lauf", "\(report.editDifference)")
            row("Modellrettungen · iPhone / Archiv", "\(report.local.rescues) / \(report.archived.rescues)")
        }
        .font(.footnote)
        .padding(.vertical, 8)
    }

    private func row(_ title: String, _ detail: String) -> some View {
        let layout = size.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 3))
            : AnyLayout(HStackLayout(alignment: .firstTextBaseline, spacing: 10))
        return layout {
            Text(title)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            if !size.isAccessibilitySize { Spacer(minLength: 0) }
            Text(detail)
                .monospacedDigit()
                .fontWeight(.semibold)
                .fixedSize(horizontal: false, vertical: true)
        }
        .accessibilityElement(children: .combine)
    }
}
