import SwiftUI

struct AdaptInspectionView: View {
    let primary: TrioAdapt.Readout
    let comparison: TrioAdapt.Readout?
    let otherName: String
    let policy: TrioAdapt.ReviewPolicy
    let otherPolicy: TrioAdapt.ReviewPolicy
    var compareDeadlines = false
    @State private var expanded = false

    var body: some View {
        AdaptCard {
            Text("Prüftermine").font(.headline)
            history(primary, name: "TrioAdapt", rule: policy, color: AdaptPalette.adaptive)
            if let comparison {
                history(comparison, name: otherName, rule: otherPolicy, color: AdaptPalette.reference)
            }
            if compareDeadlines, policy == .standard, otherPolicy == .standard, let comparison {
                AdaptCertaintyView(primary: primary, comparison: comparison, otherName: otherName)
            }
            DisclosureGroup("Einzelne Entscheidungen", isExpanded: $expanded) {
                VStack(alignment: .leading, spacing: 10) {
                    Text("Stunden seit Versuchsbeginn nach dem Einlauf. Jeder Termin sieht nur den vorausgegangenen Tag.")
                    if let records = primary.appointments?.deferralEvidence, !records.isEmpty {
                        Text(
                            "„Kurzfristig“ bedeutet zehn Minuten vor der Tagesgrenze. Ein Strich markiert eine ausgelassene Prüfung. Nur eine Markierung mit Ausrufezeichen bezeichnet eine tatsächlich ausgelassene Änderungsmöglichkeit."
                        )
                    } else if primary.appointments != nil {
                        Text(
                            "Früh geplante Termine bleiben bestehen. „Kurzfristig“ bedeutet beim Vorlaufversuch zehn Minuten vor der Tagesgrenze. Ein Strich markiert eine ausgelassene Prüfung."
                        )
                    }
                    if policy == .spaced || primary.appointments != nil {
                        Text(
                            "Ein ausgelassener Anlass bedeutet, dass die Modellregel eine Änderung erlaubt hätte. Diese wird nur auf einer Kopie geprüft und bleibt ohne Wirkung."
                        )
                    }
                    details(primary, name: "TrioAdapt", rule: policy)
                    if let comparison {
                        details(comparison, name: otherName, rule: otherPolicy)
                    }
                }
                .font(.footnote)
                .padding(.top, 8)
            }
            .font(.subheadline)
        }
    }

    @ViewBuilder private func history(
        _ data: TrioAdapt.Readout, name: String, rule: TrioAdapt.ReviewPolicy, color: Color
    ) -> some View {
        if let checks = try? data.inspections(rule) {
            let count = checks.filter(\.changed).count
            let missed = checks.filter(\.missed).count
            VStack(alignment: .leading, spacing: 8) {
                Text(name).font(.subheadline.weight(.semibold))
                    .foregroundStyle(color)
                HStack(spacing: 4) {
                    ForEach(checks) { check in
                        VStack(spacing: 5) {
                            Image(systemName: icon(check))
                                .font(.body.weight(.medium))
                                .foregroundStyle(check.scheduled || check.missed ? color : Color.secondary)
                            Text("\(check.hour) h").font(.caption2).monospacedDigit()
                        }
                        .frame(maxWidth: .infinity)
                        .accessibilityElement(children: .ignore)
                        .accessibilityLabel("\(check.hour) Stunden. " + label(check))
                    }
                }
                .dynamicTypeSize(...DynamicTypeSize.xxLarge)
                Text(summary(count, missed: missed, checks: checks))
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        } else {
            Text("Prüfverlauf nicht verifizierbar.").font(.footnote)
        }
    }

    private func icon(_ check: TrioAdapt.DisplayReview) -> String {
        if check.missed { return "exclamationmark.circle" }
        if !check.scheduled { return "minus" }
        if check.changed { return "checkmark.circle.fill" }
        if check.event == .blocked || check.event == .limit { return "lock" }
        if check.event == .inadequate { return "questionmark.circle" }
        return "circle"
    }

    private func summary(_ changes: Int, missed: Int, checks: [TrioAdapt.DisplayReview]) -> String {
        let performed = changes == 1 ? "1 Änderung" : "\(changes) Änderungen"
        let offered = checks.filter(\.scheduled).count
        let early = checks.filter { $0.invitation == .advance }.count
        let late = checks.filter { $0.invitation == .short }.count
        var terms = [offered == 1 ? "1 Prüfung" : "\(offered) Prüfungen", performed]
        if early > 0 { terms.append("\(early) im Voraus geplant") }
        if late > 0 { terms.append("\(late) kurzfristig") }
        if offered < checks.count {
            terms.append(missed == 1 ? "1 ausgelassener Anlass" : "\(missed) ausgelassene Anlässe")
        }
        return terms.joined(separator: " · ")
    }

    private func label(_ check: TrioAdapt.DisplayReview) -> String {
        guard let lead = check.timingLabel else { return check.label }
        return lead + " · " + check.label
    }

    @ViewBuilder private func details(_ data: TrioAdapt.Readout, name: String, rule: TrioAdapt.ReviewPolicy) -> some View {
        if let checks = try? data.inspections(rule) {
            Text(name).fontWeight(.semibold)
            ForEach(checks) { check in
                HStack(alignment: .firstTextBaseline, spacing: 8) {
                    Text("\(check.hour) h").monospacedDigit()
                    Spacer(minLength: 0)
                    Text(label(check)).multilineTextAlignment(.trailing).fixedSize(horizontal: false, vertical: true)
                }
                .accessibilityElement(children: .combine)
            }
        }
    }
}
