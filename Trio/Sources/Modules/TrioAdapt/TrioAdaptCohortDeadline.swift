import SwiftUI

/// The same opportunity to cancel a daily check for both controllers. These are counts
/// from the complete group in memory. No real reminders or device callbacks are scheduled.
struct AdaptCohortDeadline: View {
    private typealias Lead = TrioAdapt.ReviewCertainty.Lead
    private typealias Deadline = TrioAdapt.Cohort.Deadline
    let group: TrioAdapt.Cohort
    let subject: Int?
    @State private var scenario: TrioAdapt.Scenario?
    @State private var lead = Lead.ten

    var body: some View {
        AdaptCard {
            Text("Wie viele Prüfungen bleiben?").font(.headline)
            Text("Tägliche Regel · " + (subject.map { String(format: "Profil %03d", $0) } ?? "Alle Profile"))
                .font(.subheadline.weight(.medium))
            Text("Beide Regler dürfen einen Termin auslassen, sobald eine Änderung an diesem Tag ausgeschlossen ist.")
                .font(.footnote).foregroundStyle(.secondary)
            Picker("Bedarfsverlauf", selection: $scenario) {
                Text("Alle fünf Verläufe").tag(nil as TrioAdapt.Scenario?)
                ForEach(TrioAdapt.TransferTrial.scenarios, id: \.self) { item in
                    Text(item.title).tag(Optional(item))
                }
            }
            .pickerStyle(.menu)
            .accessibilityIdentifier("trioadapt.group.deadline.scenario")
            Picker("Gleicher Vorlauf", selection: $lead) {
                ForEach(Lead.allCases, id: \.self) { value in
                    Text(value.deadlineTitle).tag(value)
                }
            }
            .pickerStyle(.menu)
            .accessibilityIdentifier("trioadapt.group.deadline.lead")
            if let row = group.deadline(lead, scenario: scenario, subject: subject) {
                results(row)
            } else {
                Text("Für diese Auswahl fehlen vollständige tägliche Verläufe.")
                    .font(.footnote)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
    }

    @ViewBuilder private func results(_ row: Deadline) -> some View {
        Text("\(row.cases) Paare mit je fünf möglichen Terminen")
            .font(.subheadline.weight(.medium))
        count("TrioAdapt", row.offers, row.edits, row.daily, AdaptPalette.adaptive)
        count("Trio 1.1.0", row.referenceOffers, row.referenceEdits, row.daily, AdaptPalette.reference)
        Text(balance(row.sameRuleDelta))
            .font(.subheadline.weight(.semibold))
            .monospacedDigit()
            .accessibilityIdentifier("trioadapt.group.deadline.delta")
        Text("Bei Trio allein entfallen durch die Terminregel bereits \(-row.timingDelta) von \(row.daily) möglichen Prüfungen.")
            .font(.footnote)
        Divider()
        Text("\(row.fewer) Paare mit weniger, \(row.same) mit gleich vielen und \(row.more) mit mehr Angeboten bei TrioAdapt.")
            .font(.footnote)
        Text("Weniger Angebote und weniger Änderungen zugleich in \(row.both) von \(row.cases) Paaren.")
            .font(.footnote.weight(.medium))
        Text(
            "Davon erfüllen \(row.withCGM) auch alle drei Glukosekriterien bei täglicher Prüfung. Diese Zahl berücksichtigt keine Verläufe mit festem Profil."
        )
        .font(.footnote)
        Text("Der Vorlauf verändert keine Profilentscheidung. Die Zählung misst keine Arbeitszeit im Alltag.")
            .font(.footnote).foregroundStyle(.secondary)
    }

    private func count(_ name: String, _ offers: Int, _ edits: Int, _ daily: Int, _ color: Color) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(name).foregroundStyle(color).font(.subheadline.weight(.semibold))
            Text("\(offers) von \(daily) angeboten · \(edits) geändert")
                .font(.footnote.monospacedDigit())
            GeometryReader { proxy in
                ZStack(alignment: .leading) {
                    Capsule().fill(Color.secondary.opacity(0.13))
                    Capsule().fill(color).frame(width: proxy.size.width * CGFloat(offers) / CGFloat(daily))
                }
            }
            .frame(height: 8)
            .accessibilityHidden(true)
        }
        .accessibilityElement(children: .combine)
    }

    private func balance(_ value: Int) -> String {
        if value == 0 { return "Gleich viele Angebote bei gleichem Vorlauf" }
        let count = abs(value)
        let noun = count == 1 ? "Angebot" : "Angebote"
        let difference = value > 0 ? "mehr" : "weniger"
        return "\(count) \(noun) \(difference) bei TrioAdapt"
    }
}

extension TrioAdapt.ReviewCertainty.Lead {
    var deadlineTitle: String {
        switch self {
        case .sixHours: return "6 Stunden vorher"
        case .twoHours: return "2 Stunden vorher"
        case .hour: return "1 Stunde vorher"
        case .end: return "Am Tagesende"
        default: return "\(rawValue) Minuten vorher"
        }
    }
}
