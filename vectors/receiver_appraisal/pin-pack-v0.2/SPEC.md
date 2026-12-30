# Receiver Verdict Pin Pack v0.2.0 — SPEC (pinned 2026-12-29)

Missing evidence is not a pass. A record can verify and still not be
relyable now. This pack pins 28 declared-state vectors for the
receiver-side verdict: given a record's declared state, may a receiver
rely on it now? It supersedes v0.1.0 (20 vectors, pinned 2026-12-28,
zip sha256 5e502701) only for new pins; v0.1 stays pinned as-is.

## Verdicts (six-value outward profile over four-value core)
ALLOW / REFUSE / NOT EVALUABLE / STALE, plus ALLOW_CONDITIONAL
(evidence complete, named condition, receipt required before ALLOW)
and ESCALATE (evidence complete, policy requires a named human by a
deadline; not evidence insufficiency).
Priority: REFUSE > NOT EVALUABLE > STALE > ESCALATE >
ALLOW_CONDITIONAL > ALLOW. Timeout never auto-allows. A condition or
escalation without name/owner/deadline is NOT EVALUABLE.
Conformance (did the verifier follow its rules) and reliance (may a
receiver rely now) are separate layers; this pack pins reliance.

## What v0.2 changes (20 -> 28)
- Denial provenance (V21-V23, credit Todd Kirton): a denial known only
  through an integrity-failed record, or of unknown provenance, is
  NOT EVALUABLE; an independently established denial is REFUSE even
  when integrity also fails. Earlier denial vectors now state
  denial_provenance=independent explicitly.
- Control declared-none (V24, Sankalp/Roel shape): explicit
  declared-none is not silence; owner decision 2026-12-29 reads ALLOW.
  Silence about controls remains NOT EVALUABLE.
- Restore dated-pass bounded (V25, Roel/Venkat): dated pass plus
  explicit bounded restore reads ALLOW_CONDITIONAL, restore-only,
  named review receipt required. No dated pass remains NOT EVALUABLE;
  reviving withdrawn authorization remains REFUSE.
- Governing effective instant (V26-V28, credit Larry Lewis / Alan
  Karp, 2026-12-29): signed revocation held with the governing
  instant unstated is NOT EVALUABLE; governing=signed is REFUSE for
  reliance; a stated future effective instant is ALLOW_CONDITIONAL
  with a named recheck. V13/V14 now name
  governing_effective_instant=signed, which v0.1 assumed silently.
- Measured divergence: the v0.1 checker on these 28 vectors scores
  24/28; mismatches are exactly V21, V23, V25, V26 — the semantic
  changes above. That divergence is the reason to re-pin, stated
  plainly rather than hidden.

## Rules the vectors pin (carried from v0.1)
- Integrity PASS proves bytes, not identity, authority, or truth.
  Integrity failure: authority is NOT EVALUATED, never PASS.
- Clearance absent = NOT EVALUABLE; clearance explicitly denied or
  from the wrong authority = REFUSE. Absence and denial are different.
- revoked_at is the authority-declared effective time, read under the
  governing effective instant above.
- Status missing = NOT EVALUABLE; status stale = STALE. Pure expiry
  = STALE.
- Control declaration: for_check + rule_expected_to_fail. A must-fail
  control that passed (missed control) = REFUSE.
- Compound faults resolve by priority, never by averaging.

## Run it (one command)
    python3 check.py vectors.json
Expected: TOTAL 28/28; always-allow baseline 2/28, diverges 26/28.
Stdlib only, deterministic, no network. Exit code is nonzero unless
TOTAL is 28/28.

## Second implementation, defined
Implement the verdict from this SPEC + vectors.json expected values
without copying check.py logic line-for-line; then run your
implementation against the same 28 vectors and publish the receipt
(command, platform, output hash, divergences). Agreement on all 28,
including the must-fail control, is the acceptance bar for v0.2.
Independent execution of check.py is welcome and credited as such;
it is not a second implementation. Divergences are credited to the
finder and folded into the next version with named credit, as Todd's
denial-provenance split was folded into this one.

## Credits for field shapes (not claimed as pre-existing theory fields)
Todd Kirton denial provenance; Larry Lewis / Alan Karp governing
effective instant; Kai whole-history digest order; Rajesh dispatch
snapshot/cutoff; Sankalp/Roel control declaration; Blockwave/Minik
revoked_at authority time; Roel restore dated pass; Venkat restore
bounds; Great Node asserted_by provenance.

## Limits / non-claims
Declared synthetic states, same-operator reference run, double-run
byte-identical. Adoption is zero. Second implementations were
received and run against v0.1 (Blockwave, Todd); their public
receipt/code is not yet verified, and neither is claimed as adoption
or endorsement. This pack invites re-pinning against v0.2.
AI-assisted drafting; Xinghua Zhao is responsible.
