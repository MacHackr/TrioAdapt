import SwiftUI

struct AdaptCohortContrast: View {
    typealias Group = TrioAdapt.Cohort
    let contrast: Group.Contrast
    let twin: Group.StableContrast?
    let open: (Group.Key) -> Void
    @State private var showAll = false
    private var measure: Group.Measure { contrast.measure }
    private var count: Int { contrast.items.count }
    private var visible: ArraySlice<Group.Item> { contrast.items.prefix(showAll ? count : 3) }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Divider()
            Text(measure.groupTitle).font(.headline)
            Text(measure.note)
                .font(.footnote)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            total("TrioAdapt", value: format(contrast.left, n: count), tone: AdaptPalette.adaptive)
            total("Trio 1.1.0", value: format(contrast.right, n: count), tone: AdaptPalette.reference)
            total("Differenz", value: format(contrast.delta, n: count, signed: true), tone: .primary)
            Text("TrioAdapt minus Trio · \(count) Paare · sechs Tage je Verlauf")
                .font(.caption).foregroundStyle(.secondary)
            if let twin {
                stable(twin)
            }
            if let common = contrast.common {
                reachability(common)
            }
            Divider()
            Text("Wie gleichmäßig ist der Unterschied?").font(.subheadline.weight(.semibold))
            balance(contrast.pairs, name: "Einzelfälle")
            balance(contrast.profiles, name: "Mittelwerte je Profil")
            Text(
                "Niedriger und höher beziehen sich auf die gewählte Messgröße bei TrioAdapt. Ein Mittelwert kann Unterschiede zwischen Startwerten verdecken."
            )
            .font(.caption)
            .foregroundStyle(.secondary)
            Divider()
            Text(measure.higherIsBetter ? "Stärkste Abnahme zuerst" : "Stärkste Zunahme zuerst")
                .font(.subheadline.weight(.semibold))
            Text("Antippen öffnet den Vergleich des zugehörigen Einzelfalls.")
                .font(.caption).foregroundStyle(.secondary)
            ForEach(visible) { item in
                pair(item)
            }
            if count > 3 {
                Button(showAll ? "Nur drei Paare zeigen" : "Alle \(count) Paare zeigen") {
                    showAll.toggle()
                }
                .buttonStyle(.bordered)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
    }

    private func reachability(_ common: [Group.Item]) -> some View {
        let left = contrast.items.filter { !$0.leftOpen }.count
        let right = contrast.items.filter { !$0.rightOpen }.count
        let hits = common.reduce(0) { $0 + $1.left }
        let reference = common.reduce(0) { $0 + $1.right }
        return VStack(alignment: .leading, spacing: 5) {
            Label("Ist die Schwelle erreichbar?", systemImage: "ruler")
                .font(.subheadline.weight(.semibold))
            Text("Außerhalb der Skala · TrioAdapt \(left) · Trio \(right)")
            if common.isEmpty {
                Text("In keinem Paar liegt die Schwelle auf beiden Skalen.")
            } else {
                Text(
                    "Auf beiden Skalen möglich in \(common.count) von \(count) Paaren. Davon mit Reaktion bei TrioAdapt \(hits), bei Trio \(reference)."
                )
            }
            Text(
                "Der Vergleich oben enthält weiterhin alle Paare. Eine Begrenzung des Faktors schließt eine Reaktion der übrigen Regelung nicht aus."
            )
            .foregroundStyle(.secondary)
        }
        .font(.footnote)
        .fixedSize(horizontal: false, vertical: true)
        .accessibilityElement(children: .combine)
    }

    private func stable(_ value: Group.StableContrast) -> some View {
        VStack(alignment: .leading, spacing: 9) {
            Divider()
            Text("Was ändert sich durch den Wechsel?").font(.subheadline.weight(.semibold))
            total("Differenz bei konstantem Bedarf", value: format(value.stable, n: count, signed: true), tone: .primary)
            total("Zusätzliche Differenz", value: format(value.extra, n: count, signed: true), tone: .primary)
            Text(
                "Vom Unterschied oben ziehen wir den bei konstantem Bedarf ab. Profil, Mahlzeiten, Messstörungen und Prüfregel sind für jedes Paar gleich."
            )
            .font(.caption).foregroundStyle(.secondary)
            Text("Je Paar · \(value.lower) negativ · \(value.equal) null · \(value.higher) positiv")
                .font(.caption.monospacedDigit())
            Text("Das vergleicht beide Gesamtverfahren. Den Beitrag des Nachlernens allein misst es nicht.")
                .font(.caption).foregroundStyle(.secondary)
        }
        .fixedSize(horizontal: false, vertical: true)
        .accessibilityIdentifier("trioadapt.group.stable")
    }

    private func total(_ name: String, value: String, tone: Color) -> some View {
        LabeledContent(name) {
            Text(value)
                .fontWeight(.semibold)
                .monospacedDigit()
                .multilineTextAlignment(.trailing)
                .foregroundStyle(tone)
        }
        .accessibilityElement(children: .combine)
    }

    private func balance(_ result: Group.Balance, name: String) -> some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(name).font(.footnote.weight(.semibold))
            GeometryReader { proxy in
                let total = CGFloat(result.lower + result.equal + result.higher)
                HStack(spacing: 0) {
                    AdaptPalette.adaptive.frame(width: proxy.size.width * CGFloat(result.lower) / total)
                    Color.secondary.opacity(0.24).frame(width: proxy.size.width * CGFloat(result.equal) / total)
                    AdaptPalette.reference.frame(width: proxy.size.width * CGFloat(result.higher) / total)
                }
                .clipShape(Capsule())
            }
            .frame(height: 8)
            .accessibilityHidden(true)
            Text("\(result.lower) niedriger · \(result.equal) gleich · \(result.higher) höher")
                .font(.footnote.monospacedDigit())
        }
        .accessibilityElement(children: .combine)
    }

    private func pair(_ item: Group.Item) -> some View {
        let subject = String(format: "%03d", item.id.subject)
        let id = subject + " / " + String(item.id.seed)
        return Button {
            open(item.id)
        } label: {
            HStack(spacing: 8) {
                VStack(alignment: .leading, spacing: 4) {
                    Text("Profil " + id).font(.subheadline.weight(.medium).monospacedDigit())
                    Text(format(item.left, n: 1) + " gegenüber " + format(item.right, n: 1))
                        .font(.footnote.monospacedDigit())
                        .foregroundStyle(.secondary)
                    Text("Differenz " + format(item.delta, n: 1, signed: true))
                        .font(.footnote.monospacedDigit())
                    if measure == .by24 || measure == .by48 {
                        if !item.leftOpen { Text("Grenze bei TrioAdapt").font(.caption) }
                        if !item.rightOpen { Text("Grenze bei Trio").font(.caption) }
                    }
                }
                Spacer(minLength: 0)
                Image(systemName: "chevron.right").font(.footnote.weight(.semibold))
            }
            .frame(minHeight: 44)
            .padding(11)
            .background(Color.secondary.opacity(0.07), in: RoundedRectangle(cornerRadius: 12))
        }
        .buttonStyle(.plain)
        .accessibilityIdentifier("trioadapt.group.case.\(item.id.subject).\(item.id.seed)")
    }

    private func format(_ value: Int, n: Int, signed: Bool = false) -> String {
        let sign = signed && value > 0 ? "+" : ""
        if measure.isTime {
            let percent = 100 * Double(value) / Double(n * TrioAdapt.Readout.count)
            return sign + percent.formatted(.number.precision(.fractionLength(3))) + (signed ? " Punkte" : " %")
        }
        if measure.isHit && !signed { return "\(value) von \(n)" }
        return sign + String(value)
    }
}

extension TrioAdapt.Cohort.Measure {
    var shortGroupTitle: String {
        switch self {
        case .tir: return "Ziel"
        case .below70: return "< 70"
        case .below54: return "< 54"
        case .changes: return "Profil"
        default: return groupTitle
        }
    }

    var groupTitle: String {
        switch self {
        case .tir: return "Zeit im Zielbereich"
        case .below70: return "Zeit unter 70 mg/dl"
        case .below54: return "Zeit unter 54 mg/dl"
        case .changes: return "Profiländerungen"
        case .rescues: return "Simulierte Rettungen"
        case .by24: return "Faktorreaktion bis 24 h"
        case .by48: return "Faktorreaktion bis 48 h"
        case .return24: return "Faktorrückkehr bis 24 h"
        case .falseShift: return "Fehlreaktionen"
        }
    }

    var note: String {
        switch self {
        case .tir: return "70 bis 180 mg/dl einschließlich. Mittlerer Anteil der Sensorzeit, Differenz in Prozentpunkten."
        case .below54,
             .below70: return "Mittlerer Anteil der Sensorzeit, Differenz in Prozentpunkten. Die Zeit unter 54 ist auch in der Zeit unter 70 enthalten."
        case .changes: return "Summe ausgeführter Änderungen nach der täglichen Modellregel. Der Zeitaufwand eines Menschen wurde nicht gemessen."
        case .rescues: return "Summe zusätzlicher Kohlenhydratgaben der Simulation. Sie können die beobachtete Zeit in niedrigen Bereichen verkürzen."
        case .by24,
             .by48: return "Zahl der Fälle, in denen der interne Faktor mindestens die halbe Verschiebung über ein ausreichendes Zeitfenster abbildet. Beide Verfahren verwenden unterschiedliche Faktoren."
        case .return24: return "Binnen 24 Stunden nach dem Ende der Störung erstmals wieder nahe am Ausgangsfaktor. Alle Fälle zählen, auch ohne vorherige Faktorreaktion."
        case .falseShift: return "Zahl der Fälle, in denen sich der Faktor trotz konstantem Modellbedarf in einem Sechsstundenfenster ausreichend verschiebt."
        }
    }
}
