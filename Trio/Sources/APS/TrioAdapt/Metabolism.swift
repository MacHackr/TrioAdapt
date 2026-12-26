import Foundation

/// Shared by the Trio iPhone target and the standalone SwiftPM test harness.
enum TrioAdapt {}

extension TrioAdapt {
    /// Public simulator coefficients only. Neither this type nor its hidden state is a controller input.
    struct VirtualAdult: Sendable {
        let number: Int
        let carbRatio, questCF, daily: Double
        let initial: SIMD16<Double>
        let bw, ib, kabs, kmax, kmin, b, d, vg, vi, vmx, km0, k2, k1, p2u: Double
        let m1, m2, m4, m30, ki, kp2, kp3, f, ke1, ke2, fsnc, vm0: Double
        let kd, ksc, ka1, ka2, u2ss, kp1: Double

        var stationaryHourlyInput: Double { u2ss * bw / 100 }
    }

    /// The two pathways can vary separately in stress tests. Values are hidden from the controller.
    struct Perturbation: Sendable, Equatable {
        let peripheral: Double
        let hepatic: Double
        let absorption: Double

        init(_ need: Double = 1, hepatic: Double? = nil, absorption: Double = 1) {
            peripheral = need
            self.hepatic = hepatic ?? need
            self.absorption = absorption
        }
    }

    /// Swift port of simglucose 0.2.11, patient/t1dpatient.py, Jinyu Xie (MIT).
    /// See Research/Model/LICENSE-simglucose.txt. Stage derivatives use minutes, mg and pmol/kg.
    /// The controlled perturbation and fixed-step RK4 integrator are local to this experiment.
    struct Metabolism: Sendable {
        typealias State = SIMD16<Double> // 13 physiological states plus three unused zero lanes
        enum Failure: Error { case invalidInput, invalidState }

        private let p: VirtualAdult
        private var state: State
        private var remainingFood = 0.0
        private var lastStomach = 0.0
        private var eaten = 0.0
        private var eating = false

        var plasma: Double { state[3] / p.vg }
        var interstitial: Double { state[12] / p.vg }

        init(_ subject: VirtualAdult) {
            p = subject
            state = subject.initial
            lastStomach = subject.initial[0] + subject.initial[1]
        }

        /// One simulated minute. A meal is enqueued once and consumed over multiple minutes.
        mutating func advance(
            unitsPerMinute: Double,
            newMeal: Double,
            perturbation: Perturbation
        ) throws {
            guard unitsPerMinute.isFinite, unitsPerMinute >= 0, newMeal.isFinite, newMeal >= 0,
                  perturbation.peripheral.isFinite, perturbation.peripheral > 0,
                  perturbation.hepatic.isFinite, perturbation.hepatic > 0,
                  perturbation.absorption.isFinite, perturbation.absorption > 0
            else { throw Failure.invalidInput }
            remainingFood += newMeal
            let portion = min(5, remainingFood)
            remainingFood -= portion
            if !eating, portion > 0 {
                lastStomach = state[0] + state[1]
                eaten = 0
            }
            eating = portion > 0
            eaten += portion
            let dBar = lastStomach + eaten * 1000
            let nutrient = portion * 1000
            let input = unitsPerMinute * 6000 / p.bw
            // The stomach-emptying rate can change rapidly at the onset of eating.
            // Use four RK4 substeps per minute, holding the inputs fixed over that minute.
            for _ in 0 ..< 4 {
                let k1 = derivative(state, nutrient, input, dBar, perturbation)
                let k2 = derivative(state + k1 * 0.125, nutrient, input, dBar, perturbation)
                let k3 = derivative(state + k2 * 0.125, nutrient, input, dBar, perturbation)
                let k4 = derivative(state + k3 * 0.25, nutrient, input, dBar, perturbation)
                state += ((k1 + k4) + (k2 + k3) * 2) / 24
            }
            guard plasma.isFinite, interstitial.isFinite, plasma > 0, interstitial > 0 else {
                throw Failure.invalidState
            }
        }

        private func derivative(_ x: State, _ food: Double, _ input: Double, _ dBar: Double, _ change: Perturbation) -> State {
            var dx = State.zero
            let stomach = x[0] + x[1]
            let gastric: Double
            if dBar > 0 {
                let left = 2.5 * (stomach - p.b * dBar) / (dBar * (1 - p.b))
                let right = 2.5 * (stomach - p.d * dBar) / (dBar * p.d)
                gastric = p.kmin + (p.kmax - p.kmin) * 0.5 * (tanh(left) - tanh(right) + 2)
            } else {
                gastric = p.kmax
            }
            dx[0] = -p.kmax * x[0] + food
            dx[1] = p.kmax * x[0] - x[1] * gastric
            dx[2] = gastric * x[1] - p.kabs * x[2]
            let appearance = p.f * p.kabs * x[2] / p.bw
            let production = max(0, p.kp1 - p.kp2 * x[3] - p.kp3 * x[8])
            let excretion = p.ke1 * max(0, x[3] - p.ke2)
            let exchange = p.k1 * x[3] - p.k2 * x[4]
            let uptake = (p.vm0 + p.vmx * x[6]) * x[4] / (p.km0 + x[4])
            dx[3] = production + appearance - p.fsnc - excretion - exchange
            dx[4] = exchange - uptake

            // Scaling delivery kinetics changes the lag, keeping eventual absorption complete.
            let fast = p.ka1 * change.absorption * x[10]
            let slow = p.ka2 * change.absorption * x[11]
            let transfer = p.kd * change.absorption * x[10]
            dx[5] = -(p.m2 + p.m4) * x[5] + p.m1 * x[9] + fast + slow
            let insulin = x[5] / p.vi
            dx[6] = p.p2u * (insulin / change.peripheral - p.ib - x[6])
            dx[7] = p.ki * (insulin / change.hepatic - x[7])
            dx[8] = p.ki * (x[7] - x[8])
            dx[9] = -(p.m1 + p.m30) * x[9] + p.m2 * x[5]
            dx[10] = input - fast - transfer
            dx[11] = transfer - slow
            dx[12] = p.ksc * (x[3] - x[12])
            for lane in [3, 4, 5, 9, 10, 11, 12] where x[lane] < 0 {
                dx[lane] = 0
            }
            return dx
        }
    }
}
