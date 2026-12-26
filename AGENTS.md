# TrioAdapt

Work in MacHackr/TrioAdapt on `experimental/development` only. The immutable
comparison is `baseline/v1.1.0`, commit
`3491b2b12894cabc5701f9b036be00e25c685485` (nightscout/Trio v1.1.0).
Do not change any other branch, upstream, tag, or submodule. Do not force push.
Check the working tree and the remote before resuming. Preserve others' work.

Read `DEVELOPMENT_LOG.md` before making changes. Each checkpoint should record
what changed, what was tested, limitations and the next step. Include the log
in the commit. Push each meaningful commit immediately using
`git push origin HEAD:refs/heads/experimental/development`. Check the result.
If access fails, preserve the commit locally and report the failure.

## Research boundaries

- Isolated engineering bench only. No person, insulin, patient data or therapy
  advice. No clinical safety or efficacy claims from simulation.
- Integrate in the existing Trio iPhone target. Separate virtual actuation
  from device telemetry. A learned decision must never command a physical
  pump, change a stored therapy profile or enter a remote control channel.
  Treat a missing or ambiguous connection as unavailable. Test this boundary.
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
