extension TrioAdapt.Cohort {
    /// TA-25, whole comparison only. The online algorithm never sees its stable twin.
    struct StableContrast: Equatable, Sendable {
        let cases: Int
        let observed: Int
        let stable: Int
        var extra: Int { observed - stable }
        let lower: Int
        let equal: Int
        var higher: Int { cases - lower - equal }
    }

    /// The other three groups in the app use a different experimental controller.
    /// The inputs may be ranked in opposite orders, so match the keys before counting signs.
    func stableContrast(
        _ measure: Measure, scenario: TrioAdapt.Scenario, policy: TrioAdapt.ReviewPolicy, subject: Int? = nil
    ) -> StableContrast? {
        guard family == .primary || family == .transfer, scenario != .stable, measure.isTime || measure == .changes,
              let observed = contrast(measure, scenario: scenario, policy: policy, subject: subject),
              let stable = contrast(measure, scenario: .stable, policy: policy, subject: subject),
              stable.items.count == observed.items.count else { return nil }

        let unchanged = Dictionary(uniqueKeysWithValues: stable.items.map { ($0.id, $0.delta) })
        var lower = 0
        var equal = 0
        for item in observed.items {
            let key = Key(subject: item.id.subject, seed: item.id.seed, scenario: .stable, policy: policy)
            guard let prior = unchanged[key] else { return nil }
            if item.delta < prior { lower += 1 }
            if item.delta == prior { equal += 1 }
        }
        return StableContrast(
            cases: observed.items.count, observed: observed.delta, stable: stable.delta, lower: lower, equal: equal
        )
    }
}
