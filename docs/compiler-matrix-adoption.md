# Controlled compiler matrix adoption

This bounded rollout implements the repository portion of workspace imagery-d
issue #16. The newly executed contracts exposed source/fixture defects, recorded below.
The bounded corrections preserve the intended public semantics and add no trust boundary. Repository scope and release requirements remain those in the README
and release checklist.

## Policy and recipes

The controlled Linux x86-64 comparison selects exactly DMD 2.111.0, 2.112.1,
2.113.0 and LDC 1.41.0, 1.42.0, 1.43.0 with DUB 1.40.0. DMD 2.112.0 remains
an optional diagnostic point, outside this six-version recipe.
The selected fast baseline pair is DMD 2.111.0 / LDC 1.41.0. Neither repository
previously published a minimum compiler/frontend floor; these tested points do
not create or raise one. Broader comparison results are diagnostics, not a
support promise. No compiler workaround or safety/test suppression is added.

Run all six with the versioned wrappers under `~/.local/bin`:

```sh
DUB=dub-dlang-baseline python3 tools/test-compiler-matrix.py
```

Run one exact compiler (CI passes setup-dlang's actual `$DC`, never `ldc`):

```sh
DUB=dub-dlang-baseline python3 tools/test-compiler-matrix.py \
  --compiler "$HOME/.local/bin/ldc-1.41.0" --expected ldc-1.41.0 \
  --output evidence/compiler-matrix/single
```

The runner verifies executable version and DUB 1.40.0 before running checks.
It refuses nonempty DFLAGS / DUB_BUILD_TYPE overrides. Use a fresh output
directory for every run: existing evidence is never overwritten. Every stage
runs independently after toolchain validation, including after a test failure;
the process returns nonzero if any stage fails. No global DUB add-local or local
sibling dependency checkout is required.

`unit-default` uses normal `dub test --force --verbose` discovery, without a
configuration override or a debug/release build override. The current root
packages contain no unittest blocks; a successful generated runner is therefore
only a discovery/build smoke check, not substantive unit coverage. The separate
contract/consumer stages exercise the existing checks. `release` builds the
library with DUB's standard release recipe; it does not claim unit execution.
Verbose logs preserve the actual compiler flags, including default safety and
bounds settings.

Transport additionally runs `dub test --root=tests` against the new small
path-dependent DUB test fixture. It discovers the unchanged `transport_test.d`
and public-root-import `consumer_probe.d` unittest blocks. There is no separate
compile-negative suite in this base. Existing negative runtime assertions are
retained.

The local HTTP range/EOF/PUT probe now uses a DUB path-dependent consumer fixture
and the selected compiler instead of hardcoded dmd plus `../containers-d` source
paths. Its test server binds an available loopback port and verifies the exact
four uploaded bytes. This also repairs the old shell's whitespace-stripped `od`
comparison against a spaced string. The probe's HTTP semantics are unchanged.


## CI tiers and evidence

`compilers.yml` keeps the fast pair on develop pushes and PRs to develop.
The six-version controlled comparison runs weekly, on manual dispatch and on
PRs while establishing the compiler baseline. Matrix entries do not cancel siblings;
failed diagnostics remain failures, with no continue-on-error masking. Workflows
have read-only repository permissions and upload logs even when tests fail.
Schedules only execute once the workflow is on the remote default branch.

`portability.yml` is a separate manual Windows/macOS check using the compiler's
bundled DUB (`any`), with the actual version recorded (TC-0013). It is not part
of the Linux controlled comparison. These portability jobs have not been run
locally or on GitHub in this rollout. Existing documentation/publication workflows
are unchanged; no DDox is run by these checks.

Each compiler directory retains command/exit logs, full compiler version output
(frontend / LLVM backend for LDC), DUB version, DUB description and resolution
errors, exact source commit, working-tree status, SHA-256 source/dependency file
manifests, tool executable hashes and final build-product hashes in result.json.
Resolved dependency versions and paths are recorded separately from compile
failures. Source hashes cover code, recipes, examples, benchmarks and workflows;
log/evidence files are excluded to avoid self-referential identity. A green YAML
parse or workflow definition is not execution evidence. Local observations and
remote/platform gaps are recorded below.

## Local observations

All six exact compiler versions passed the final local recipe (24 substantive stage outcomes, plus toolchain identity and dependency resolution). Final receipts are in `evidence/compiler-matrix/2026-12-08-final/`. Earlier failed attempts are historical diagnostics, not acceptance receipts. Hosted checks on the committed head remain to be evaluated.

The real tests fixture exposed a FileSink test that read before explicit close, and a capacity getter that reported logical chunks after reset rather than retained reservation. The fixture now closes before reading; the wrapper records a bounded payload-reservation high-water mark, including partial final chunks, without claiming physical allocation measurement. Reset/reuse and the maximum-byte cap are exercised.


Independent bounded review of production head 472d4dda73794b3ba0ab1dd87cec26cf4cc768c4 found no actionable issue in normally returning append/write, configured-limit rejection or reset/reuse. Separate payload-allocation instrumentation and arbitrary-precision overflow controls pass on floor DMD/latest LDC; the base fails the reservation oracle. Recovering after allocation Error is outside the API verdict: the injected OOM partially changed the provider before the wrapper could update its reservation. This is not a recoverable-allocation-failure or process-memory contract. Original report, sources and command receipts are retained in evidence/compiler-review-2026-12-08/.
