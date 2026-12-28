# TrioAdapt

Work in MacHackr/TrioAdapt on `experimental/development` only. The immutable
comparison is `baseline/v1.1.0`, commit
`3491b2b12894cabc5701f9b036be00e25c685485` (nightscout/Trio v1.1.0).
Do not change any other branch, upstream, tag, or submodule. Do not force push.
Check the working tree and the remote before resuming. Preserve others' work.

Read `DEVELOPMENT_LOG.md` before making changes. After an interruption,
use [the recovery guide](Research/CONTINUITY.md) and the live reference
inventory to distinguish completed profiles from a still-active cache.
Each checkpoint should record
what changed, what was tested, limitations and the next step. Include the log
in the commit. Push each meaningful commit immediately using
`git push origin HEAD:refs/heads/experimental/development`. Check the result.
If access fails, preserve the commit locally and report the failure.

## Completed research snapshot

- The final inventory and release checks are described in
  [CONTINUITY.md](Research/CONTINUITY.md). From a clean checkout, start with
  `python3 -B Research/Study/final_check.py --scope quick` and
  `python3 -B Website/tools/verify_site.py --complete` using the documented
  dependencies. The full audit is `--scope all --jobs 3`. Use a fixed
  snapshot. Do not mix an in-progress publication into the audit.
- Preserve the sealed [reference index](Research/Results/ReferenceIndex.json)
  and [result index](Research/Results/ResultsIndex.json). Do not regenerate
  them to silence an inconsistency. Report the first failing path and step.
  New confirmatory experiments should have a new protocol, versioned data
  separate from this snapshot and genuinely unrevealed cases.
- Read [the outcome table](Research/Results/README.md) together with the
  [main analysis](Research/Results/Analysis/README.md). Reduced modeled
  edits were not a reliable joint improvement in edits and glucose times.
  The tests cover synthetic cases only. The next platform checks are
  [Xcode and the isolated bench](Research/IPHONE.md). Never connect this
  development product to a person or allow learned commands to reach a pump.

## Research boundaries

- Isolated engineering bench only. No person, insulin, patient data or therapy
  advice. No clinical safety or efficacy claims from simulation.
- Integrate in the existing Trio iPhone target. Separate virtual actuation
  from device telemetry. A learned decision must never command a physical
  pump, change a stored therapy profile or enter a remote control channel.
  Treat a missing or ambiguous connection as unavailable. Test this boundary.
- The volatile bench input is the newest local SGV after the pre-batch
  sync date, once required writes finish. A minute stream can have history
  entries at minutes 0/4/8 and eligible clock samples at 0/5/10. Keep
  normal history thinning independent. Do not retain extra samples or
  bind a second ticket while waiting for the first. Recheck
  `BenchReadingTests`, `BenchInflightTests`, the Apple `BenchStorageTests`
  and `Research/Support/check_isolation.py` after sensor-path changes.
  Capture a plugin reading's session before dispatch. Never acquire a new
  token during decoding or storage. Test same-driver restarts with
  `BenchQueryTests`, `Research/Support/check_bench_pipeline.py` and
  `Research/Support/check_shared_target.py --route`.
- Leave the upstream Swift oref implementation and its golden fixtures intact.
  Run the actual reference code. Describe any harness assumptions. Do not
  present a proxy for a settings review as observed human behaviour.
- Use paired synthetic scenarios, causal inputs and disjoint development and
  evaluation cases. Keep negative outcomes. Report low exposure and recovery,
  as well as mean time in range. Document code, parameters, seeds, toolchain
  and checks necessary to reproduce results. Keep large temporary traces,
  build products, secrets and device identifiers out of git.
- The project website comes last. Its figures must trace to recorded runs.
  Distinguish Swift package checks, iOS builds and physical bench tests.

- For a full portable Debug run use the serial test invocation in
  `Research/README.md`. Full simulations and concurrent lifecycle tests can
  compete for the same cooperative executor. Preserve real callback
  deadlines. Do not mask failures by increasing time limits.

## Resume a study

- Start with `Research/ATLAS.md`, `Research/PROTOCOL.md` and the last
  entries of `DEVELOPMENT_LOG.md`. Check the immutable revision with
  `git rev-parse origin/baseline/v1.1.0` if the tracking ref is present.
- The research entry points, cache ownership, exact case sets and resumption
  rules are in `Research/Study/README.md`. An interrupted run or
  `*.partial.csv` must stay outside the final comparisons. Never merge
  outputs from different binary versions without auditing equivalence.
- Before a checkpoint, run targeted tests plus the quick checks in the
  project README where applicable. Keep `Research/Support/apple.sh` for
  Apple hosts. A parser pass on Linux is not an iPhone build.
- The documented Linux baseline has four unmatched upstream rate values.
  Preserve the originals and report new differences separately.
  The locked TA-01 winner and evaluation matrix remain frozen even if a
  follow-up method looks better. Label any new procedure and its test
  population, timing, uncertainty and adverse scenarios separately.

## Follow-up experiments

- TA-04 selection is frozen at `54e6a861d` (index 477). The two qualified
  Swift type names on the integration commit do not change its 14 values.
  `python3 Research/Study/forecast_freeze.py` reproduces both complete
  rankings from integer counts. Keep the three manifest-bound inputs
  (`FORECAST_SEARCH.md`, `forecast_search.py`, `forecast_runner.py`) with
  their archival versions when reproducing this selection.
- `validation` is a synthetic experiment identifier only. Profiles 201–208
  were reserved for TA-04. Do not select or tune a new method on them.
  `cadence` uses the same eight profiles but a different observation policy.
  Keep these separate from the exploratory repeats of older scenarios.
  See `Research/Study/FORECAST.md` and `Research/Study/CADENCE.md`.
- For iPhone integration, inspect `Research/BENCH.md` and
  `Research/DEVICE_MATRIX.md`. Run `check_identity.py`, `check_isolation.py`
  and `check_shared_target.py` in `Research/Support`. The latter type-checks
  the portable subset without the package-only condition. The Apple SDK
  build and the physical isolated device test remain separate checks.

## TA-06 and TA-07 continuity

- TA-06b (`Research/Study/SENSOR.md`) uses the two pre-existing
  predictive controllers. Keep its adverse results, including the
  absence of updating after repeated gaps, even if a later method
  addresses the failure. Identical counts can conceal a frozen estimate.
- Read `Research/Study/FORKS.md`, `Research/Model/MEAL_MEMORY.md` and
  `Research/Study/FORK_SELECTION.md` before TA-07 work. Training is
  confined to 001, 002, 901–904 with seeds 9031–9054. Candidate
  selection uses the same development profiles with seeds 9061–9066.
  Keep profiles 301–308 sealed until the program and selection are frozen.
  Do not fit on previously evaluated profiles or replace an earlier arm.
- Preserve the original copies of the manifest inputs listed by
  `Research/Study/fork_runner.py`. Use a new work folder when they change.
  Never expose a training fork, a learned event choice or a simulation
  decision to the device timing path, saved profiles or therapy APIs.
  TA-07 changes the simulated meal policy, so keep its system comparison
  distinct from the original common-meal comparisons.

## Frozen coordination policy and missing-data experiments

- TA-07 now has an immutable selection. `meal_freeze.py` reproduces
  the ranking across 20,160 development cases and checks the audit
  of 672 standalone trajectories. The selected memory index is 5.
  Also use 5 for the comparison without memory. The original TA-04
  combination remains 477. Neither selected method may be replaced
  with a parameter set chosen on the later results.
- Only after this freeze may `Research/Model/meal_design.py` generate
  the new 301–308 cohort. The name of this study is `coordination`.
  Preserve the 14 common criteria and the 12 additional warnings.
  Keep previous cohorts separate when repeating those experiments.
- TA-08 is an exploratory clock experiment on earlier cohorts.
  The original policy is `restart`, the prespecified candidate is
  `partial`, with `whole` and `join` as additional controls.
  `Research/Study/GAPS.md` defines the rows and tests. The default
  clock in TA-04 and TA-07 stays unchanged.
- `Research/Study/PREFIX.md` governs a study-only reuse of identical
  reference histories. All 30 byte comparisons are required before
  starting each new series. Existing single-case campaigns keep the
  original binary and cache. No controller state crosses an iPhone
  experiment, a device boundary or a simulation subject.

## Review planning

- Read `Research/Study/NOTICE.md` before TA-09. Do not mix the five
  synthetic clock checks, simulated invitations, missed actionable
  opportunities and real changes of the simulated profile. There are
  no notifications or changes to a person's settings.
- Fit only on development IDs with seeds 9070–9087. Thresholds use
  9088–9099 and both controller histories per scenario. Use 9067–9069
  only for workflow tests. The main rule sees 18 hours and no future
  data. Only the separate late variant has an additional input.
- Profiles 301–308 were used in TA-07. Report TA-09 on these and
  the earlier cohorts as exploratory. The original controller
  comparisons, including TA-05's missed events, stay unchanged.

## TA-09 timing follow-up

- Keep the original ranking and both missing cutoffs at `b876e0ef4`.
  The first procedure reduces to excluding locked dates. Do not
  present this as benefit from prediction. `notice_lock.py` checks
  the archival integer transfer before any later comparison.
- TA-09b, defined in `Research/Study/REVIEW_BOUND.md`, is a separate
  exploratory procedure. Early planning uses ranked groups only
  from the frozen calibration. The late check is a reachability
  statement about the artificial daily reviewer. It has no meaning
  as a medical deadline. Confirm identical daily trajectories except
  the reviews, and count short-notice requests separately.

## Transfer reference execution

- The pre-measurement technical amendment `Research/Study/TRANSFER_EXECUTION.md`
  supersedes the earlier single-run execution instruction only for the
  previously unstarted reference of TA-03 and only upon verification.
  Require the old 30 controls plus ten full TA-03 single-run controls,
  byte equality of the 320 archived TA-03 adaptive cases, upstream
  integrity and two further independent checks before the final
  report. The original TA-03 binary stays the direct control.
  Never overwrite a historical binary or mix trial series.

## TA-10 competing explanations

- Follow `Research/Study/REGIMES.md` before generating any TA-10
  development data. Only 001, 002 and 901–904 are development
  profiles. Preserve the seed splits and do not read held-out groups
  for selection. The passive estimator is a diagnostic only.
- Each completed hour ends with the current sensor observation and
  the *previous* virtual receipt. Hidden change, profile dither,
  subject, seed, scenario and synthetic plasma are never inputs to
  the observation model. The relative change of an edited profile
  may be used separately for accounting.
- Preserve the original selections and all existing score tables.
  No experiment may write preferences, enter the physical driver
  command path or reuse a previous simulation's state.

## TA-10 selection checkpoints

- Preserve the original copies of `REGIMES.md`, `REGIME_FIT.md`,
  `REGIME_TRACKING.md` and `REGIME_FEEDBACK.md` in Research/Study.
  They define separate groups for learning, temporal selection,
  and feedback. Keep manifest-bound inputs unchanged. Reproduce
  earlier results from their commit if any input is later revised.
- The scalar and vector implementations must agree before release
  of either model. Use all 120 temporal choices and all 36 feedback
  choices. The two prospective tests use different seed ranges.
  Archive any failure of the harm criteria even if another endpoint
  improves and do not change the TA-01 decision rule.

## TA-11 paired model profiles

- Read `Research/Study/OFFSET.md` before generating new profiles.
  Do not open the profile generator until the response selection
  `regime_freeze.py` has passed its full replay and been pushed.
- Treat 9301 and 9302 as two initial conditions of the same four
  numerical profiles. They share the exact tape generated with
  9300, including sensor noise and meal errors. Never count them
  as eight independent profiles. The neutral auxiliary group has
  no original Trio arm.
- Use only the frozen controllers. Preserve all sign reversals,
  counterexamples, low observations and missing responses. The
  14 comparisons are a check on prior hypotheses. No parameter
  may be reselected from the held-out results.

## TA-12 counterfactual review schedules

- Read `Research/Study/NECESSITY.md`. This is a retrospective
  burden analysis. A schedule selected with access to future
  synthetic outcomes must never enter an app decision or be
  described as an achievable reminder policy.
- Keep shared and controller-specific daily targets separate.
  Unknown or impossible minima must stay explicit. Retain the
  original TA-01 conclusions unchanged, including negative cases.
- Before accepting any compressed schedule enumeration, cover
  all 32 masks exactly once per case. Check direct controls and
  verify the identical full bytes at fixed, daily and any
  previously calculated two-opportunity endpoints.

## TA-12 direct checks after the first twelve controls

- Keep the original controls and matrix unchanged. All twelve control
  cells had a single profile history across 32 schedules. The technical
  supplement in `Research/Study/NECESSITY_AUDIT.md` therefore selects
  28 other cells by branching alone. Require 896 direct, full-byte
  comparisons and report the remaining single-class cells, if any.
  Do not treat this targeted verification set as an outcome cohort.

## TA-13 matched unperturbed trajectories

- Read `Research/Study/PAIRED_TIME.md`. This is a retrospective
  measurement of sensitivity and persistence. The stable twin and
  knowledge of future events must never be supplied to a controller.
- Compare all ten raw histories per controller, initial state and seed.
  Require the same clock, stimulus tape and pre-change history plus the
  full common first day of a pulse and its matching persistent change.
  Never count a missed observation or an unfinished series as a return.
- Keep absolute glucose outcomes alongside all distances. Two identical
  adverse curves are a counterexample to interpreting proximity as
  good control. Retain the original TA-01 analysis and criterion.

## TA-14 one prospective deferral

- Read `Research/Study/DEFERRAL.md`. This is a separate synthetic
  decision experiment on TA-01, TA-04 and TA-07. Never use a
  future outcome, a patient's data, a device, the true model
  change or the identity of the controller to make this decision.
  Do not convert an experimental omission into a reminder policy
  or a change to real settings.
- Fit the specified ridge score only on seeds 11000–11127 of
  development profiles 001, 002, 901–904. Select a threshold on
  11128–11191. Keep 11192–11287 closed until this choice, its
  evidence and implementation are fixed and pushed. Program
  checks use 10992–10999. The five earlier TA-12 groups are
  exploratory repeats only, after the freeze.
- A reachable downward change, an incomplete prefix, a prior
  low in the prefix, or day five precludes a learned deferral.
  The first eligible opportunity consumes the single choice.
  Require the real closed-loop test trajectory to match its
  prespecified branch. Never report a deferred opportunity as
  a reduction without counting all later changes.

## TA-01 remaining sensitivity series

- Read `Research/Study/SENSITIVITY_EXECUTION.md` before running
  original `stress` or `settings` cases. This amendment covers only
  those two previously unstarted reference series. Require the
  historical direct controls, all earlier fingerprints, independent
  history checks and the specified late spot checks before final use.
  Keep the original primary and model single-case programs unchanged.
  Never import a compressed history into the primary run's cache.

## TA-15 simultaneous outcomes

- Read `Research/Study/JOINT_CASES.md`. This descriptive supplement
  must not change TA-01's cohort decision or select a new model.
  Use only complete nominal groups and closed-loop results, pairing
  both reference policies with the same profile, seed and scenario.
  Keep control comparisons separate from original Trio comparisons.
- Preserve equality in glucose comparisons and strict inequality for
  fewer edits. Always account for the zero-edit comparison cases,
  temporary changes, unchanged controls, and both directions together.
  A simulation pair is never an independent additional patient.

## TA-14 fixed decision

- The threshold is −90918900, position 100. Verify the exact
  weights and eight options with `deferral_fit.py` and
  `deferral_verify.py`. Preserve the selection SHA-256
  `90aa93df719686a98e0c5b601e480d0542a02c7762de2e7646241ad0eda0de88`.
  It met the minimum case counts but duplicated the deliberately
  simple rule in the selection set. Do not equate sufficient case
  counts with evidence for benefit. Do not change the threshold.
- Build a new release only after pushing the decision. Use that
  executable for the reserved test, then for all five exploratory
  groups. See `Research/Study/DEFERRAL_RUN.md`.

## TA-16 limits of the response measure

- Read `Research/Study/FACTOR_BOUNDS.md`. This is a diagnostic
  for the internal clocks, never a new endpoint or tuning target.
  Use the original division by the 24-hour pre-event median. Do
  not apply this argument to the changing twin ratios in TA-13.
- Include all cases in the primary denominator. An accessible
  threshold is only a necessary condition. A mechanically excluded
  response is neither a success nor evidence of clinical failure.
  Keep the full contrast and its two additive components distinct
  from conditional rates among accessible cases.

## TA-17 paired virtual receipts

- Read `Research/Study/ACTUATION.md` before extracting receipts.
  Fixed profile only. Use TA-13's exact uncompressed source hashes
  and pairs. Keep the two 24-hour endpoints and the different
  factor and glucose clocks apart. A magnitude threshold is a
  descriptive measure only, never a set point.
- Report dimensionless differences relative to each matched stable
  day. Retain the three signed components with one denominator,
  check lattice membership before conversion and reject zero
  denominators. No exposure of device or dosing controls.

## TA-18 appointment timing

- Read `Research/Study/CERTAINTY.md`. This descriptive supplement
  must apply the **same** lossless timing rule to both sides,
  including the original Trio trajectories. Do not compare only
  invitations under adaptation with five daily reference checks.
- Use only the standard daily rule in the five TA-13 groups.
  Keep a guaranteed action distinct from a possible direction,
  verify all 289 prefixes per day with failures among admissible
  futures, and never move the actual execution earlier.
  These synthetic opportunities are unrelated to device timing.

## TA-19 profile weights

- Read `Research/Study/PROFILE_WEIGHTS.md`. This is a separate
  audit of the 14 common criteria on the four complete eight-profile
  plans. Reconstruct the original draws and compare them with
  the finite eight-profile distribution. Keep the same profile
  weights for all fourteen endpoints. Preserve both point and
  interval decisions from the original reports.
- The fraction of reweightings meeting all criteria measures
  sensitivity within this finite set. Do not present it as a
  clinical probability, significance or an adjusted joint interval.

## TA-20 first review

- Read `Research/Study/FIRST_REVIEW.md`. This is a retrospective
  information bound for the five existing examination dates of
  each fixed controller. Pair sustained and temporary disturbances
  using the same subject and seed. Require the TA-12 schedule
  certificates and TA-13 first decision identities.
- Preserve the two individual glucose constraints, missing minima
  and all zero-edit targets. Verify the common first choice and
  common whole calendar against explicit ordered pairs. Separate
  own daily targets from daily original Trio. A shared first
  choice is necessary, never sufficient for a deployable policy.

## TA-21 sequential model weighting

- Read `Research/Study/POOLING.md` and `POOLING_EVALUATION.md`.
  Preserve all five estimators and the chosen TA-01 planner.
  Only the prospective scores of already issued forecasts may
  change model weights. Reset both predictions and weights
  on a break. Never use hidden truth, future samples, calendar
  identity or a different arm's observations for learning.
- No parameter selection. Compare the adaptive and uniform pool
  in their own synthetic loops. Separate the auxiliary loss bound
  from any glucose outcome. Recheck TA-01 and TA-03 per-history
  digests and preserve all results, including the negative ones.
  Do not edit the existing fingerprinted exporters or simulations.

## TA-22 delayed quantiles

- Read `Research/Study/BANDS.md` and `BANDS_EVALUATION.md` before
  changing or reproducing this experiment. Keep TA-01 intact.
  Only use independently reset synthetic worlds. No live input,
  user settings, external actuation or parameter selection.
- Score the forecast at its original horizon and context before
  any replacement. Discard open labels across breaks and count
  them. Never treat a bound on the number of online errors as a
  guarantee about glucose or an unobserved alternative action.
- Always run both fixed and updated limits and the original
  predictive design. Check all historical SHA-256 values and keep
  the two stimulus groups separate from the prior cohorts.
- The iPhone comparison uses `BandComparison` and the shared
  `ComparisonRun` worker over 736 synthetic selections. Keep the
  issuance context separate from the time of resolution. Never
  draw an ordered strip for crossed estimates. After all three
  archive groups are available run the strict 1,472-trajectory
  check in `Research/Study/BANDS_RUN.md`, then the Apple target.

## Retrospective low values

- `Research/Study/EXPOSURE.md` fixes a descriptive breakdown of
  existing metrics. Preserve the original decision rules. Compare
  complete matrices only. A 15-minute episode requires three
  consecutive low readings, but the longest low run includes shorter
  spans. Missing observations split runs even if the next value
  is low. A date change alone is not an interruption.
- `app_plasma.py` generates only retrospective model zone changes,
  separately from the original sensor projections. Run it with
  `--write` for each complete app-data plan after verifying its
  original pack. Keep the unrounded state at the start of the step
  separate from the within-step minimum. Run the read-only `all`
  audit after all seven plans, plus `all --raw` on a full cache.
  A model state must never enter a controller or a hardware adapter.
- The app may inspect the supplementary zones only after the
  simulation. Bind every pack by name, revision, full key set and
  per-case trace digest. Missing model information is not zero.
  Run the Swift release archive check in `Research/Study/EXPOSURE.md`
  with all 96 pairs before final reporting. Keep the two thresholds
  strict and use the scenario clock when navigating across days.

## App callback path

- After editing sensor intake, readiness, pump refresh or the APS
  callback, run the two stand-alone checks in `Research/BENCH.md`
  against an up-to-date module. Their queues and devices are local
  doubles. Keep extraction unambiguous. Never link the fixtures
  into the app. Preserve the separation from native Apple tests.

- Run `python3 Research/Support/check_driver_ownership.py` after
  changing driver lifecycle or storage callbacks. Old sender
  identities cannot delete, restore or replace an active manager.
  Sensor identity includes the source subscription as well as the
  manager. Keep the final deletion check on the main actor.

## TA-23 · Sensitivity of the review proxy

- Follow `Research/Study/REVIEW_SENSITIVITY.md`. This is a
  retrospective check of inference from published measurements.
  Preserve the 81 shared count rules and report the eight
  single-coordinate changes separately. Use only the fixed and
  standard histories for each side. Never use another trajectory's
  glucose after a different action history, or assume an edit
  remained absent merely because its later data are unknown.
- Validate on the complete TA-12 calendar archive and on both
  observed settings rules. Neither changes the main analysis.
  Bounds on edits are not intervals for glucose or human effort.
- Keep the TA-23 grid in the iPhone app read-only. Require every
  profile before displaying the full group. Separate the two offset
  conditions. The first changed decision links to its recorded case
  and marks the last observed day, never a fabricated continuation.
- Before a final status, use the offline command in
  `Research/Study/README.md` on a fixed commit. Do not write to the
  research data archive after publishing its final index.

## Presentation input checks

- After rebuilding the portable module, use
  `python3 Research/Support/check_render_inputs.py -c release` to
  execute the actual pre-render setup of the Apple rendering suites on
  Linux. Update the inventory and extraction tests if the view tests
  change. This does not compile SwiftUI or execute the Apple renderer.
  See `Research/BENCH.md` and retain the Apple simulator and device checks.

## App build and reporting boundary

- Keep the regular local Xcode build free of repository-wide
  formatting, release-note downloads and dSYM uploads. Run
  `python3 Research/Support/check_xcode_project.py --workspace --baseline`
  with all submodules and the baseline commit. The Apple script
  uses the workspace check even when history is shallow.
- The experimental app must not register for remote push, enable
  analytics or crash reporting, or perform a diagnostics check-in.
  This includes anonymous and debug paths. Retain the local self-test
  and keep the original request-format fixtures independent of transport.
  Other services and device drivers may require network isolation.

## TA-24 · Paired clocks

- Follow `Research/Study/CLOCK_OVERLAP.md`. This descriptive analysis
  uses the seven complete iPhone reference families. Preserve both
  separate observation clocks, the common stimulus digest and missing
  slots. Rows represent the original, columns the designated learner.
  The tables describe paired simultaneous states, never transitions.
  Do not feed either side's display data into a controller.

## TA-25 · Learning under changed and stable demand

- Preserve the three-arm design in `Research/Study/LEARNING_CONTRAST.md`.
  Even in validation, compare the first controller with its own
  learning-off control and the unchanged original. Match the TA-13
  histories, never pool distinct groups or count reused controls as
  independent observations. A favorable difference of differences
  does not supersede an unfavorable direct result.

## TA-25b · Robustness of the difference from stable demand

- Keep the paired TA-23 comparisons separate, including both offset
  directions and both dynamic references. Follow
  `Research/Study/STABLE_BOUNDS.md`. This study reuses the same
  stable comparator for both directions. The added contrast
  concerns the complete controllers, not learning in isolation.

## TA-25c · Close the primary rule grid in simulation

- Keep `Research/Study/RULE_COMPLETION.md` separate from TA-23 and
  TA-25b. The only modified source in the temporary historical build
  may be the threshold comparisons of the synthetic observer.
  Before replaying alternatives, verify both original control runs.
  Complete all 81 rules including temporary and stable demand. Keep
  a record of every extra full simulation and the original bounds.

## App checks for the time overlap

- The optimized LowArchiveTests recompute the selected experiment.
  After all TA-24 archives have been committed, use
  `TRIOADAPT_COMPLETE_LOWS=1` for all 1,016 paired comparisons,
  spanning two signals, seven windows and three areas. Keep
  post-trial model plasma separate from the live pathway.

## App checks for the matched stable comparator

- For the app's two first-controller groups, compare each aggregate
  and profile with the original TA-25 cases under
  `TRIOADAPT_COMPLETE_GROUPS=1`. Limit this display to the
  whole-controller contrast. Other app groups use other methods.

## App replay across the seven reference families

- Preserve the fixed choices and local-vs-archived direction in
  `Research/PHONE_REPLAY.md`. The process producing a fresh local
  readout must receive no archived inputs. Keep exact model-zone and
  CGM comparisons separate. These checks cover the portable app event
  stream, not native Apple compilation, hardware or clinical use.

- Keep historical raw caches outside Git. Only finalized original-arm
  exports prepared by `original_archive.py pack <series>` go under
  `Research/Results/Originals`. Never reconstruct missing measurements from
  rounded tables or from phone views. Never restore into a campaign cache.
  Use `check all --rescore` for the final 12 series. Restoring a recorded
  export is not an independent rerun of the controller.

## Portable check of view data bindings

- After changing the native views, run
  `python3 -B Research/Support/check_view_bindings.py --controls` on
  Linux with Swift 6.2. Keep the 27 files synchronized with the
  inventory. Stub only external presentation and device signatures.
  Do not replace the real shared model. Both deliberate bad reads in
  the temporary dashboard must be rejected. This is supplementary to
  the iOS SDK build and rendering checks in `apple.sh`.

## Project website

- Keep the German static site in `Website/` usable offline. Only serve
  completed, verified experiments. Never treat a partial table or an
  inferred glucose trajectory as a result. Derive displays from the
  archived files and keep the original method, synthetic profiles,
  both glucose signals, and changes versus review opportunities distinct.
- Keep the iPhone app as the only integrated experimental system.
  Website controls explore synthetic results only. Do not accept
  personal glucose data or add a therapy, account, device or tracking API.
  Preserve local font licenses and test keyboard, mobile, desktop,
  reduced motion and the self-contained export before delivery.

## TA-26 · Can a profile-specific choice avoid the shared trade-off?

- Use `Research/Study/PROFILE_ASSIGNMENT.md` before computing choices.
  This exploratory question arose after the shared primary result was
  known. Freeze one existing method per profile across starts, scenarios,
  policies and time. Never splice trajectories or mix cohorts.
- Count all assignments separately from the four fixed held-out-start
  checks. Validate each homogeneous comparison against its published
  14 differences. Require a complete transfer reference for that group.
  The test uses simulated counterfactuals and is not an app policy.

## Check the archived reference against the app

- The final audit runs `original_projections.py all`. This reconstructs the
  seven original reference families for the native display into temporary
  folders. Keep the paired daily cases with the spaced schedule. Do not
  fall back to a live campaign cache when an archived trajectory, restored
  review or model zone differs.
- Compare all original pulse windows from TA-10c, fixed meal histories in
  TA-06c and the scheduled and omitted appointments in TA-05. Regenerate
  all TA-10c contrasts from both sides with `final_check.py --scope learning`
  or as part of `--scope all` on a sealed snapshot. These are consistency
  checks using the original measurement functions. Hardware behavior,
  independent model validity and clinical performance remain unverified.

## TA-27 · Persistence after first detection

- Follow `Research/Study/SIGNAL_PERSISTENCE.md` before evaluating the
  archived factors. Preserve the existing TA-01 signal definitions and
  separately identify sustained response, transient return, and stable
  false alarms for the first controller and the original. Never replace
  a glucose outcome or a changed setting with a signal count.
- Recheck `python3 Research/Study/signal_report.py all`. This reuses the
  archived TA-24 streams and cross-checks all 768 clocks against the
  original timing and matched TA-15/16 observations. The same first and
  sustained ticks drive the chart in `Website/tools/study.py`.

## TA-28 · Retrospective estimator-state intervention

- Follow `Research/Study/RETURN_STATE.md`. This counterfactual is told
  the time of return and can never be treated as a candidate, a live
  trigger or part of the app. Keep the unaltered control and every
  interval before the diagnostic event byte-identical to the archived
  reference for the first learned method. Keep the constant-control
  intervention, fixed profiles, both model families and every seed.
- Verify `python3 Research/Study/return_report.py all`. Rebuilding
  the isolated diagnostic executable additionally requires the original
  Git objects and portable Swift module. See `RETURN_STATE.md` before
  changing the replay or projection format.
