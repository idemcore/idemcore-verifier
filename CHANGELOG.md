# Changelog

## Unreleased

## 4.0.0 (2027-01-02)

* **Complete 12-Peak Unified Zero-GPU WebAssembly Verifier (`zk-poe-wasm-v2/idemcore_zk_poe_m5_wasm.wasm`, 825,137 B, SHA-256 `6edae6294402c588b605bb4de83bcdc24111c1117198fc818236bd8f6e6a3006`):** adds offline WASM verification exports for all 5 remaining peaks alongside existing Layer-4 ZK-PoE v1–v3 and Layer-5 ZK-Agent:
  * **Peak #7 v2 (ZK-Compliance 28/28L, `IDEMZUNC` v2 / `IDEMZUNP` v2):** `verify_zk_compliance_28l_cert` (plus `verify_zk_pot_training` and `verify_zk_compliance_cert`) covering all 28/28 layers of unmodified stock `Qwen3-1.7B`, 4/4 0-bit parity `NVIDIA H100 == AMD Instinct MI300X`, 40/40 WASM tamper rejections, Paper #7 v2.0 (`10.5281/zenodo.25868158`).
  * **Peak #8 v2 (ZK-Multimodal 27/27 ViT + 48/48 MoE, `ZMUL` v3 / `ZMUP` v3):** `verify_zk_multimodal_chain` for unmodified stock `Qwen3-VL-30B-A3B` (225 B policy, 3.69 MiB / 4.96 MiB bundles, 30/30 WASM tamper rejections), Paper #8 v2.0 (`10.5281/zenodo.25869619`).
  * **Peak #10 v2 (ZK-KV-Cache O(1) 310/310 tensors, `IDEMZKV1` v2 / `IDEMZKVP` v2):** `verify_zk_kvcache_o1` (plus `verify_zk_recursive_o1`) for unmodified stock `Qwen3-1.7B` (103 B policy, constant O(1) 69,632 B / 88,064 B proof size for T=16==64==128, 12/12 0-bit parity `CPU == NVIDIA H100 == AMD Instinct MI300X`, 108/108 tamper rejections), Paper #6 v2.0 (`10.5281/zenodo.25871214`).
  * **Peak #11 v4 (ZK-PrivateWeights Zero-Gap 310/310 tensors, `ZPRW` v4 / `ZPRP` v4):** `verify_zk_private_weights_receipt` for unmodified stock `Qwen3-1.7B` (160 B policy, 27,436,047 B / 35,548,051 B receipts, `zero_weight_leak = true`, 4/4 0-bit parity `NVIDIA H100 == AMD Instinct MI300X`, 38/38 WASM tamper rejections), Paper #9 v1.0 (`10.5281/zenodo.25885847`).
  * **Peak #12 (ZK-Video+Control, `ZMVC` v1 / `ZMVP` v1):** `verify_zk_video_control_chain` for 4 frames x 27 ViT + 48/48 MoE + 6 safety gates on stock `Qwen3-VL-30B-A3B` (4,820,129 B / 6,410,543 B, 4/4 0-bit parity `NVIDIA H100 == AMD Instinct MI300X`, 36/36 WASM tamper rejections).
* **Lean 4 formal verification (`lean-verifier/`):** expands the machine-checked Lean 4 specification from 21 to **132 theorems** across 11 modules (`Invariants` 13, `ZkAgent` 8, `ZkPot` 4, `ZkCompliance` 22, `ZkRecursive` 12, `ZkKvCacheO1` 20, `ZkMultimodal` 19, `ZkPrivateWeights` 27, `ZkVideoControl` 7), **0 errors, 0 `sorry`, 0 custom axioms**.
* **Python CLI & library (`idemcore-verify==4.0.0`):** extends `parse_trusted_policy`, `verify_zk_poe_wasm`, and `idemcore-verify zk-poe --mode` to all 14 modes and 11 binary policy envelopes.
* **Standards & Zenodo alignment:** updates documentation and metadata to cite all 9 live Zenodo preprints (#1–#9) and all 6 live IETF Internet-Drafts (L1 `cross-silicon-handoff-00`, L2 `training-receipt-01`, L3 `inference-receipt-03`, L4 `zk-execution-proof-03`, L5 `agent-trajectory-proof-00`, L6 `multimodal-physical-proof-00`).
* Existing `v1.0` (`2cf910fa86b733fa2304fcdb2fc5c27847a0463c`) and all earlier commits and tags remain untouched.

## 3.0.0 (2027-01-01)

* **Layer-4 ZK-PoE v3 (sub-second batched proving, Zero-Leak Batched 48L, opt-in 128-bit Johnson soundness, Dense generality):** upgrades the unified zero-GPU standalone WebAssembly verifier (`zk-poe-wasm-v2/idemcore_zk_poe_m5_wasm.wasm`, `408.8 KiB`, SHA-256 `b2626746e564dee54c74d6035a4e5000ca56452a0c065be577184e6ef4215a17`) with additive exports `verify_v3_zero_leak_pinned`, `verify_v3_zero_leak_batched_pinned`, and full support for `V3Soundness128Bit` (`Q=68, pow_bits=26`, `128.0-bit` proven Johnson / `230.0-bit` conjectured) and unmodified stock Dense `Qwen/Qwen3-1.7B` (28 layers) alongside stock 48-layer MoE `Qwen/Qwen3-30B-A3B`. All 9 reference bundles match bit-identically (0-bit parity) between AWS NVIDIA H100 and AMD Instinct MI300X.
* **Layer-5 Idemcore-ZK-Agent (Proof-of-Trajectory, `ZAGT` v1 / `ZAGP` v1):** adds `verify_zk_agent_trajectory` to the unified WASM binary and `--mode zk-agent` to `idemcore-verify zk-poe`, verifying 4-step regulated banking wire-transfer trajectories binding Ed25519 zkTLS selective disclosure, embedded `Idemcore-ZK-PoE` step proofs, and 6 enterprise banking policy invariants (`44.2 ms` median in Headless Chromium WASM, 9/9 adversarial tampers rejected).
* **Lean 4 formal verification (`lean-verifier/`):** expands the machine-checked Lean 4 verifier specification to **21 theorems** (`13` in `Invariants.lean` including `v3_johnson_128bit_soundness` + `8` in `ZkAgent.lean`), `0` errors, `0 sorry`, `0` custom axioms.
* **Python CLI & library (`idemcore-verify==3.0.0`):** extends `parse_trusted_policy` and `idemcore-verify zk-poe` to inspect and verify `IDEMPOL1` (63.5-bit / 101-bit / 128-bit), `IDZKV2P1`, `IDEMV3PL` (Zero-Leak 48L), and `ZAGP` v1 policies.
* Existing `v1.0` (`2cf910fa86b733fa2304fcdb2fc5c27847a0463c`), `v2.0.0`, `v2.0.1`, and `v2.1.0` commits and tags are untouched.

## 2.1.0 (2027-01-01)

* **Layer-4 ZK-PoE v2 (`101.0-bit` proven Johnson / `176.0-bit` conjectured):** upgrades the standalone zero-GPU WASM verifier (`zk-poe-wasm-v2/idemcore_zk_poe_m5_wasm.wasm`, `310.5 KiB`) to support `V2Soundness100Bit` (`Q=50, pow_bits=26`), zero-public-index Private MoE Routing (`verify_v2_execution_pinned` / `IDZKV2P1`), Active-Only opening, and 32,768-token Paged KV Merkle verification while keeping full backward compatibility with all `v2.0.0` / `v2.0.1` vectors and commands.
* **Lean 4 formal soundness specification (`lean-verifier/`):** adds the machine-checked Lean 4 verifier specification (**11 theorems**, `0 sorry`, `0` custom axioms).
* **Python CLI & library (`idemcore-verify==2.1.0`):** adds pure-stdlib `idemcore-verify zk-poe` subcommand for `IDEMPOL1` / `IDZKV2P1` policy inspection and standalone WASM verification.
* **Public v2 proof vectors (`zk-poe-wasm-v2/vectors-v2/` + GitHub Release `v2.1.0` assets):** adds 48-layer stock `Qwen/Qwen3-30B-A3B` (`30.5B` total / `3.3B` active) `101.0-bit` single and 8-step batched bundles (0-bit identical across AWS NVIDIA H100 and AMD Instinct MI300X) plus the unified 3-vendor 0-bit `V2ExecutionProof` bundle.
* Existing `v1.0`, `v2.0.0`, and `v2.0.1` commits and tags are untouched.

## 2.0.1 (2027-01-01)

* **PyPI package version alignment:** sets the Python package version to `2.0.1` so it matches the `v2.0.0` GitHub release line. The `v2.0.0` release shipped the Layer-4 ZK-PoE WebAssembly verifier and proof vectors, but the Python package still declared `1.2.0`, so its PyPI upload was rejected as a duplicate. No verifier behavior changes. The `v2.0.0` tag, GitHub release, and the v1.0 commit are unchanged.

## 1.2.0 (2026-12-31)

* **Cross-silicon handoff verifier:** adds the offline `idemcore-verify cross-silicon` command for
  `idemcore-cross-silicon-handoff/v1` ([draft-wick-ai-cross-silicon-handoff-00](https://datatracker.ietf.org/doc/draft-wick-ai-cross-silicon-handoff/00/)),
  with RFC 8785 checks, five continuity invariants, and optional pinned-key Ed25519 verification.
* **Public bundle:** adds `evidence/cross-silicon-handoff-v1/`, containing the unchanged live training receipt
  for `trjob_224ef1b8dee02d91e2b13f2f`, a separate handoff summary, and clearly identified synthetic positive
  and NV-1 through NV-6 negative specification vectors.
* Existing verification commands remain available. The v1.0 and v1.1.1 commits and release tags are unchanged.

## 1.1.1 (2026-12-31)

* **Closed-shape declared-state entrance (`idemcore_verify/appraisal.py`, `idemcore-verify appraise --state`):**
  fixes a fail-open bug in `v1.1.0` where an empty JSON object (`{}`), single-field deletions from clean `P01`/`V01`,
  unknown enum values, wrong-typed or `null` required fields, or unknown extra fields evaluated to `ALLOW`. Added
  explicit required-field manifests (`DON_REQUIRED_FIELDS` 13 fields; `PIN_REQUIRED_FIELDS` 11 fields; optional
  `--state-shape auto|don|pin`). Any empty state, missing required field, unknown enum value, wrong type, `null`
  required field, or unknown extra field now fails closed to `NOT_EVALUABLE` with explicit `reason_code` naming the
  offending field (never `ALLOW`).

* **Unparseable escalation deadline:** an unparseable `deadline` (e.g. `"tomorrow"` or an invalid calendar date)
  with a named `reviewer` now returns `NOT_EVALUABLE` (`escalation_owner_or_deadline_missing`,
  `escalation.status="unparseable_deadline"`), never `ESCALATE` pending indefinitely.

* **Expired escalation timeout default:** keeps `REFUSE` as the strict fail-closed security default when an
  escalation deadline lapses, while preserving `STALE` as an explicit opt-in receiver-policy knob via
  `escalation_timeout_outcome="STALE"` (both outcomes are fail-closed and never auto-allow).

* **Regression tests (`tests/test_appraisal.py`):** adds 40+ closed-shape probes covering empty `{}`, all 13
  single-field deletions from clean `P01`, all 11 single-field deletions from clean `V01`, unknown enum values,
  wrong-typed / `null` fields, extra unknown fields, and unparseable escalation deadlines.

* **Credit:** Thanks to **Xinghua Zhao** (SynomosAI, Author of LGD, ORCID `0009-0001-0512-1237`) for independently
  running `v1.1.0` (`fe4623e`) and reporting the fail-open declared-state entrance and unparseable-deadline boundary.

## 1.1.0 (2026-12-30)

* **Baseline preservation:** commit `2cf910fa86b733fa2304fcdb2fc5c27847a0463c` remains untouched and pinned
  for Zenodo v1.0 (`10.5281/zenodo.25773216`). All `v1.1.0` changes are strictly additive and keep existing
  L1/L2/L3 `receipt`, `receipt-set`, `check`, `compare`, `keys`, and `samples` commands, outputs, and exit
  codes 100% backward-compatible.

* **Opt-in receiver-reliance appraisal (`idemcore_verify/appraisal.py`, CLI `idemcore-verify appraise`):**
  evaluates receiver-local reliance policy strictly **outside** the issuer's signature (`signed_by_issuer: false`),
  emitting `issuer_verification` and the agreed 12-field `receiver_appraisal` record separately (`receipt_ref`,
  `weights_hash`, `receiver_verdict`, `reason_code`, `evidence_as_of`, `model_qualification_state`,
  `change_authorisation_ref`, `envelope_ref`, `upstream_proof_ref`, `policy_ref`, `appraised_at`,
  `appraiser_ref`). Implements deterministic precedence
  `REFUSE > NOT_EVALUABLE > STALE > ESCALATE > ALLOW_CONDITIONAL > ALLOW`, the explicit `C05 / V07 / V21` split
  (verified cryptographic failure under a trusted key -> `REFUSE`; missing key, missing `cryptography`, or
  unproven denial on an intact record -> `NOT_EVALUABLE`) with separate `signature_state` and `key_provenance`
  fields, mandatory `reviewer` and `deadline` for `ESCALATE` (missing owner -> `NOT_EVALUABLE`; expired deadline
  fails closed), lifecycle rules (`retired` -> `STALE`, `revoked` key -> `REFUSE`), and both the default
  `draft-04-proposal` profile and legacy `draft-03` compatibility profile.

* **`training_provenance_ref` (`draft-wick-ai-inference-receipt-03` Section 7.4):** `r6-draft` receipts now
  accept the optional `training_provenance_ref` JSON object with one or more of `training_receipt_sha256`,
  `training_bundle_merkle_root`, or `oms_bundle_sha256` (64 lowercase hex; unknown keys, empty objects, and
  `null` rejected). `verify_training_provenance_ref` supports optional local dereferencing against upstream
  training/OMS provenance bundles (`weights_hash` mismatch -> `REFUSE`; required but unavailable -> `NOT_EVALUABLE`).

* **Vendored receiver-appraisal vectors (`vectors/receiver_appraisal/`):** pins Xinghua Zhao's
  (`ORCID: 0009-0001-0512-1237`) `don-vectors.json` (20 cases) and `pin-pack-v0.2` (28 cases) verbatim with
  `SHA256SUMS.txt`, explicit `C05 / V07 / V21` adjudication documentation, and a deterministic offline runner
  (`run_appraisal_vectors.py`).

* **Clean offline test skips without `cryptography`:** crypto-dependent tests in `tests/test_ossf66_vectors.py`,
  `tests/test_vector_checks.py`, and `tests/test_appraisal.py` now skip cleanly via `pytest.importorskip` /
  `unittest.skipTest` when the optional `[receipt]` extra is absent, while preserving all fail-closed tests.

## 0.5.2 (2026-12-27)

* `receipt` (r6-draft): receipts from vision and OCR models carry the optional SHA-256 fields
  `input_commitment_sha256`, `output_commitment_sha256` and `output_tokens_sha256`. They are accepted when
  present (with or without `--experimental-r6`) and must be 64 lowercase hex digits; fields the schema does not
  define are still rejected. Their `attachments` entries may also carry the image metadata `id`, `bytes`,
  `mime`, `width`, `height`, `uploaded_at` and `exif`, which is checked when present. Text receipts and
  attachments with exactly `name` and `sha256` are checked as before. Regression test:
  `tests/test_vlm_receipt.py` with two real image receipts and their logs in `tests/fixtures/`.

* `tests/vectors/signed_refusal_vectors.json`: two new Unicode-escape rows, `accept-payee-unicode-escape`
  (the presented request's JSON text writes the NFC payee with the JSON Unicode escape `\u00e9` for U+00E9;
  accepted, because decoding the escape gives the identical string) and `replay-duplicate-key-unicode-escape`
  (the presented request's JSON text carries the key `payee` and the key `pay\u0065e` with the same value;
  rejected with `E_REFUSAL_DUPLICATE_KEY` by `check_signed_refusal_json`). Both store the presented request as raw
  JSON text in `request_json` and reuse the refusal, signature and canonicalisation test key of
  `replay-payee-unicode-nfd`. The verifier code is unchanged. `INDEX.md`, `MANIFEST.sha256` and
  `tests/test_signed_refusal.py` are updated. Thanks to [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the
  [escape-form boundary](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8052183891).

* `idemcore_verify/signed_refusal.py`: new raw-JSON entry point `check_signed_refusal_json(refusal_text, request_text, jwk=None, *, expected_reason_code=None)`
  and strict parser `loads_strict_json`. Duplicate object keys at any depth are rejected with `E_REFUSAL_DUPLICATE_KEY`
  (no occurrence is picked), number tokens with a fraction part or an exponent (150.0, 1.5e2, 15e1) with
  `E_REFUSAL_NON_INTEGER_NUMBER`, and invalid JSON including NaN and Infinity with `E_REFUSAL_INVALID_JSON`.
  `check_signed_refusal` on parsed dicts is unchanged. `tests/vectors/signed_refusal_vectors.json`: two new negative
  raw-token replay vectors, `replay-duplicate-key-amount` (replay JSON text carries `amount_minor` twice, 150 then 151;
  rejected with `E_REFUSAL_DUPLICATE_KEY`) and `replay-exponent-form-amount` (replay JSON text writes `amount_minor`
  as 1.5e2; rejected with `E_REFUSAL_NON_INTEGER_NUMBER`). Their presented request is stored as raw JSON text in
  `request_json`. `SPEC.md`, `INDEX.md`, `MANIFEST.sha256` and `tests/test_signed_refusal.py` are updated. Thanks to
  [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the
  [raw-token suggestion](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8018170839).

* `tests/vectors/signed_refusal_vectors.json`: three new negative canonicalisation replay vectors,
`replay-integral-float-amount` (refused `amount_minor` 150, replay written as the integral JSON float 150.0;
rejected with `E_REFUSAL_NON_INTEGER_NUMBER`), `replay-string-amount-format` (string amount `"150.00"` in the
refused request, `"150.0"` in the replay) and `replay-payee-unicode-nfd` (payee in NFC in the refused request,
NFD in the replay); the last two are rejected with `E_REFUSAL_REQUEST_MISMATCH`. Each vector records its own
`refused_request`, which is accepted with the same refusal, and its own `public_key` (a new throwaway
canonicalisation test key; the top-level key and all earlier vectors are unchanged). The module docstring of
`signed_refusal.py` now states the pre-hash rules: no Unicode normalisation of strings, no normalisation of numeric
strings, every JSON float rejected (including integral floats), and the key-order caveat for keys outside the BMP.
`INDEX.md`, `MANIFEST.sha256` and `tests/test_signed_refusal.py` are updated. Thanks to [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the
[canonicalisation suggestion](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8003751576) and to [B.T (@taheri-h)](https://github.com/taheri-h) for the [pre-hash normalisation rules](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8005149369).

* `tests/vectors/signed_refusal_vectors.json`: two new negative replay vectors that keep the payment amount unchanged,
`replay-same-signature-same-amount-changed-payee` and `replay-same-signature-same-amount-changed-currency`; both reuse the
refusal and signature of `valid-signed-refusal` and are rejected with `E_REFUSAL_REQUEST_MISMATCH`. `INDEX.md` and
`MANIFEST.sha256` are updated. Thanks to [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the
[field-level binding suggestion](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-7980057631).

* `tests/vectors/INDEX.md`: new cross-project interop reference for the signed-refusal replay vector pack in prokura-network/prokura-verify `fixtures/interop/ossf-66-signed-refusal-replay` (Apache-2.0), with the result of an independent cross-check at prokura-verify commit `c412e1a`. Thanks to [B.T (@taheri-h)](https://github.com/taheri-h), [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26), [Tom Clancy (@tclancy)](https://github.com/tclancy) and [Kuang Mi (@kuangmi-bit)](https://github.com/kuangmi-bit).

* New `idemcore_verify/signed_refusal.py` (library only, draft, for `draft-wick-ai-inference-receipt-02`): `check_signed_refusal` accepts a signed refusal only when it binds `mandate_version`, `request_digest` (SHA-256 of the canonical JSON of the refused request) and `refusal_reason_code`, the refusal matches the presented request's `request_digest` and `mandate_version`, and the Ed25519 signature verifies over the domain prefix `idemcore-refusal/r1\n` with the strict Ed25519 acceptance rules. A refusal without `request_digest` is rejected (`E_REFUSAL_UNBOUND`).
* `tests/vectors/`: new `signed_refusal_vectors.json` with 12 signed refusal vectors, including the replay case of the same signature presented against a changed payment amount under the same mandate (expected reject). `INDEX.md` describes the binding rule. Thanks to [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the suggestion.

* `receipt --key` (and `receipt-set --key`): strict Ed25519 acceptance checks run before the library signature check. A signature is rejected with `E_SIGNATURE_INVALID` when S is not smaller than L, when the public key A or the signature point R is not a canonical RFC 8032 encoding (y >= p, not on the curve, or x = 0 with the sign bit set), or when A or R is one of the eight small-order points. Before this change, the library check accepted small-order keys and small-order R with S = 0, and some non-canonical key encodings. Standard library only, no new dependency. Thanks to [B.T (@taheri-h)](https://github.com/taheri-h) and [prokura-network/prokura-verify](https://github.com/prokura-network/prokura-verify) (Apache-2.0).
* `tests/vectors/`: new `ed25519_strict_vectors.json` (strict Ed25519 vectors, most of them from prokura-network/prokura-verify, plus valid-key cases with small-order R) and five receipt-level negative vectors `r6_draft_negative_strict_ed25519_*.json` with their keys; `INDEX.md` describes the strict checks and credits B.T (@taheri-h). `tests/test_strict_ed25519.py` checks them.

* `receipt --disclosure FILE`: for a `hash_only` receipt, a disclosure `salt` shorter than 16 bytes (128 bits) is rejected (`E_DISCLOSURE_SALT_TOO_SHORT`).
* New `receipt --trust FILE` (experimental): checks that the receipt's key is listed in the trust file and was trusted at `issued_at` (`E_KEY_NOT_TRUSTED`, `E_KEY_NOT_TRUSTED_AT_ISSUED_AT`, `E_KEY_REVOKED`, `E_TRUST_FILE_INVALID`). `--json` adds a `trust` object with the separate claims.
* New `receipt-set SET.json` (experimental): checks every receipt in a set and rejects two receipts with the same `receipt_id` (`E_DUPLICATE_RECEIPT_ID`, `E_RECEIPT_SET_FORMAT`).
* `tests/vectors/`: new negative vectors for a short disclosure salt, a duplicate `receipt_id`, a key compromised or revoked at or before `issued_at`, a key not in the trust file, `issued_at` after the key's `not_after`, an invalid trust file, and an optional field present as `null`; new positive vectors for receipt sets and trust files; `r6_draft_canonical_preimage.json` with the expected canonical preimage bytes and digests. `INDEX.md` describes the new checks and credits the suggestions.

* `receipt --json`: the result adds `check_codes`, a list of stable codes (one per error, in the same order as `errors`; disclosure errors included). Exit statuses, the existing JSON fields and the text output are unchanged. The codes are listed in `idemcore_verify/receipt_r6.py` (`CHECK_CODES`) and in `tests/vectors/INDEX.md`.
* `receipt`: a receipt JSON nested deeper than 32 levels (`MAX_JSON_DEPTH`) is rejected (`E_JSON_DEPTH`). A receipt containing a JSON number that is not a whole number is rejected with the code `E_NON_INTEGER_NUMBER` (it was already rejected before).
* `tests/vectors/`: every negative vector in `INDEX.md` names the check code it must fail on. New negative vectors cover each documented check, including a floating-point number in the receipt, JSON nesting deeper than 32 levels, and a receipt signed with a different domain-separation prefix (with a control receipt signed with the spec prefix). `INDEX.md` adds a per-check coverage table and an Acknowledgements note. `MANIFEST.sha256` lists the SHA-256 of every vector file. `tests/test_vector_checks.py` checks the expected codes, the coverage and the manifest.

* `receipt`: without `--key` the command now fails closed. It prints `FAIL ... signature not checked` and exits 1, instead of printing `OK ... signature not checked`. `--structural-only` (alias `--skip-signature`) checks the fields and the log without the signature and prints `UNVERIFIED (signature not checked)`, never `OK`. `--json` adds `status` (`OK`, `UNVERIFIED` or `FAIL`) and `signature_verified`. `--key` together with `--structural-only` is a usage error (exit 2).
* `receipt`: `--experimental-r6` is no longer required and is still accepted for compatibility. The library functions still need `experimental=True`.
* `receipt --disclosure FILE`: checks disclosed `messages`, `output_token_ids` or `output_text` (and `salt` for `hash_only`) against the receipt's commitments.
* `tests/vectors/INDEX.md` lists every test vector with its command, expected exit status and expected output. New negative r6-draft vectors (tampered signature, tampered `output_token_hash`, tampered `log_chain`, tampered log) and disclosure vectors (hash_only and full, plus wrong messages and missing salt) are checked by `tests/test_vector_index.py`.
* README: where the production receipt-signing public key is published.
* Trademark note in README and evidence READMEs: wording adjusted so the red-line scan reports no BLOCK.

## 0.5.1 (2026-12-16)

* `check`, `compare`, `check-batch` and `compare-batch`: when an input file cannot be read (it does not exist, is a directory, or cannot be opened), the command now prints one line `idemcore-verify: cannot read FILE: REASON` on stderr and exits 2, instead of a Python traceback. Exit status 2 is the status already used for a usage problem. A log that is read but fails its checks still exits 1, and a passing log still exits 0.

## 0.5.0 (2026-12-16; transition profile and immediate fixes)

Implements the transition profile of the Idemcore receipt and log specification 1.0.0-rc.1.

**Rejected now** (these were already required or every checker rejects them):

* F-01: a log that does not end in a line feed.
* F-12: a log with a control character, a byte order mark or another non-ASCII
  character (comments and keyword lines included).
* F-02: `output_text_hash` that is not 64 lowercase hex digits.
* F-03: `prompt_tokens`, `output_tokens` or `variant` above 2^53-1.
* F-07: an `issued_at` that is not a real calendar date and time (year 0001 to
  9999; a leap second, :60, is allowed).
* F-10: a private member (`d`, `p`, `q`, `dp`, `dq`, `qi`, `oth` or `k`, any value) in a public key; the value is never printed.
* W-03, W-05: kept as tests (a keyword line before FORMAT; a log with no position).
* A key_id or signature that does not match its format (N-01).

**Accepted with a warning** (new `warnings` list in the result, each entry starts with
its id; rejected from 1.0.0; `--strict` makes it a failure now):

* T-1 an empty line in a log; T-2 a log index above 2^53-1;
* T-3 a duplicate JSON key or a whole number written with a fraction part or exponent;
* T-4 an empty receipt_id, model_id, engine_build or engine_version; T-5 a negative variant;
* T-6 a signature or key value that is not canonical base64url; T-7 a key set with no key.

**Key rules (A6)** in the new `idemcore_verify.keys` module and `keys` command: `kid` may be
absent and must match the key when present; `x` is canonical base64url (T-6).
The audit export root count rule (last_seq - first_seq + 1, checked against the events present
when the export holds the whole span) needs an audit export check, which this package does not have.

**r6-draft is experimental and off by default (A10).** `receipt_r6.py` stays in the package. Its
check functions need `experimental=True`, the command needs `--experimental-r6` (exit status 2
without it). Nothing is deleted.

**API.** `check_log` and `CheckResult` carry `warnings`; new `parse_log_text`, `warning_ids`,
`parse_receipt_json`, `check_receipt_text`, `load_receipt_document`, `keys.check_key`, `keys.check_key_set`.
`parse_log` now reads the whole text, so the final-LF rule applies to files.
When the lines are given already split, pass them without line terminators; the final-LF rule
does not apply to pre-split lines.

## Unreleased (evidence cleanup, 2026-12-16)

* Every folder under `evidence/` now holds one summary file only: chip, PASS, SHA-256 digests, reference digest, date and how to self-verify. Raw run logs and result files were removed from the repository. The twelve per-position format v2 logs that were in `evidence/` moved to `samples/n1-chips-2026-12/qwen2.5-1.5b/` (digest rows only) and are still recomputed by `idemcore-verify samples`. README, EVIDENCE, METHODOLOGY, RESULTS and this changelog no longer state run configuration details.
* Earlier on 2026-12-16 the evidence cards under `evidence/` were reduced to only the chip or device, the PASS result, the pinned and reference digests, the date and how to self-verify. Run-detail descriptions, build listings, internal counters and local self-test logs were removed. The bit-match digests, the pins and the verdicts are unchanged, and `idemcore-verify samples` is unchanged. A publication check (`.github/workflows/redline.yml`) now scans `evidence/` and `README.md` on every push and pull request.

## Unreleased (docs, 2026-12-15)

* README: the expected output of `idemcore-verify samples` on a clone of `main` is now `checked 235 logs (998935 rows) and 234 pairs`, as printed by the current `main` (the earlier text, 213 logs and 201 pairs, predated later sample additions). No code change.

## Unreleased (evidence, 2026-12-15, Google TPU)

* `evidence/google-tpu-v5e-2026-12-15/` and `evidence/google-tpu-v6e-2026-12-15/` add a summary for N1 on one Google Cloud TPU v5e chip and one TPU v6e chip: Qwen2.5-1.5B and Qwen2.5-7B-Instruct, every chain equal to its pin. The per-position format v2 logs are the ones already in `samples/n1-chips-2026-12/`; `idemcore-verify samples` is unchanged. Bit-exactness only, no speed claimed; one chip each.
* RESULTS no longer says that no per-position log is published for the TPU; the logs have been in `samples/` since the earlier TPU commit.

## Unreleased (evidence, 2026-12-15)

* `evidence/` added one folder per measured chip (AWS Graviton, AMD Radeon, Google Tensor, Samsung Exynos, Intel Xeon 6, MediaTek MT6891Z, Apple M2, and the chips added on 2026-12-15). Bit-exactness only, no speed claimed.
* `samples/HASHES.tsv` and `samples/PAIRS.tsv` list the twelve per-position format v2 logs of ten phones (Google Tensor G1 to G4 x4, Samsung Exynos x5, MediaTek MT6891Z x1) and two AMD Radeon cards, each paired with the Galaxy Z Fold5 log. These logs now live in `samples/n1-chips-2026-12/qwen2.5-1.5b/`. `idemcore-verify samples` reports 235 logs (998935 rows) and 234 pairs.

## Unreleased (samples, 2026-12-14)

* `samples/n1-chips-2026-12/` adds 41 format v2 logs and 26 pairs for the N1
  engine: Qwen2.5-1.5B and Qwen2.5-7B-Instruct on AWS Trainium (trn1), AWS
  Inferentia2 (inf2), NVIDIA A10G, L4 and L40S (AWS), Galaxy Z Fold5 and a Windows 11 ARM64 laptop (Snapdragon X Plus).
  `idemcore-verify samples` now reports 197 logs (971167 rows) and 186 pairs.
* README and RESULTS list the new rows. Google Cloud TPU results are listed as
  digest-checked; no per-position log is published for them.

## Unreleased (branch, not released)

* New `receipt` command: checks an `r6-draft` receipt against its format v2 log
  (receipt fields, `log_chain` equals the recomputed `CHAIN`, position count;
  Ed25519 signature with `--key`). Accepts an API log response or a public share
  response as one JSON file. Standard library only otherwise. The r6 receipt spec
  is a draft; its rules are isolated in `idemcore_verify/receipt_r6.py`
  (`R6_DRAFT`). Synthetic test vectors in `tests/vectors/r6_draft_*`.
* `receipt --key` with no `cryptography` package now exits non-zero and never
  prints `OK` (it used to print `OK` and `signature not checked`). Install the
  optional extra with `pip install 'idemcore-verify[receipt]'`.
* Synthetic vectors and tests cover the optional `attachments` and `request_id`
  fields.
* README: absolute GitHub URLs so links work on PyPI; grammar on one line;
  step 3 counts are for a clone of `main` (tag `v0.4.0` differs).

## Unreleased (samples, 2026-11-22)

* `samples/` adds format v2 logs from an AMD Instinct MI350X (measured 2026-11-22): Qwen2.5-0.5B (a) W3260, Qwen2.5-7B (b) W512
  and multi-sequence W128, Qwen2.5-7B (c) W64 and multi-sequence,
  and Idemcore 27B and 35B (MoE) short, eval and dec test sets. 27B matches
  the shared A100, H200, 3090 and 5090 set; 35B matches A100. Self-check:
  149 logs, 927,556 rows, 154 pairs. No code change.

## Unreleased (samples, 2026-11-21)

* `samples/` adds 6 format v2 logs: gpt-oss-20b x86-64 host W512 (same `CHAIN`
  as NVIDIA L40S), Galaxy Z Fold5 Qwen2.5-7B (a) first 64, and the
  Windows 11 ARM64 laptop (Snapdragon X Plus) 0.5B W240, W3260 and 7B (b) first 128. Self-check: 128 logs,
  879,132 rows, 115 pairs. No code change.
* `samples/` adds the gpt-oss-120b x86-64 host W512 log (same `CHAIN` as
  NVIDIA H100, all 512 positions). Self-check: 129 logs, 879,644 rows,
  116 pairs. No code change.
* `samples/` adds the Galaxy Z Fold5 Qwen2.5-0.5B (a) W240 and
  W3260 logs (second device run) (same `CHAIN` as the x86-64 host). Self-check: 131 logs,
  883,144 rows, 118 pairs. No code change.

## 0.4.0 (2026-11-20)

* Format v2 only. The verifier checks `FORMAT idemcore-log/v2` logs
  (SHA-256 per position and `CHAIN`). Logs in the earlier format are
  reported as "not a format v2 log" and are no longer checked; use the
  re-issued format v2 log of the same run.
* `seal` command removed.
* `samples/` now holds format v2 logs: 11 x86-64 host logs (Qwen2.5-0.5B
  (a) W3260 and W240, Qwen2.5-7B (a) W512 and first 64, Qwen2.5-7B
  (b) W512 and first 128, Qwen2.5-7B (c) W64), each with an
  independent second run where available, and 7 pairs.
* `samples/` adds the re-issued format v2 device and phone logs: 106 NVIDIA
  logs (37 single-sequence, 69 multi-sequence, gzip-compressed) and 5 Galaxy Z Fold5
  logs. Self-check: 122 logs, 874,688 rows, 109 pairs. Qwen2.5-7B (b)
  (g4) is withdrawn (model file no longer available). Still pending: see
  EVIDENCE.md.
* SPEC.md, README.md, EVIDENCE.md and RESULTS.md describe format v2 only.

## 0.3.7 (2026-11-20)

* New log format v2 (`idemcore-log/v2`), recommended for new logs: SHA-256
  for every per-position digest and a SHA-256 `CHAIN` line over the format
  tag and every position line (positions, order and digests). Canonical line
  form, so `CHAIN` can be recomputed with `sha256sum`. Multi-sequence v2 logs use
  `CHAIN <s>` lines and a SHA-256 `STREAMS` digest.
* Optional SHA-256 `SEAL` line for existing v1 logs and a `seal` command that
  adds one without changing `ALL`.
* Reference writer `format_v2_log()` and `step_digest()` in
  `idemcore_verify.core`; example vector `tests/vectors/v2_example.log`.
* Format v1 is now described as the legacy 64-bit checksum format. Its
  behaviour is unchanged: all 127 published logs and 83 pairs pass.
* CLI output names the format and counts positions
  (`format v1, 512 positions, ALL ...`); comparing logs of different formats
  is refused with a clear message.
* Documentation wording cleanup.

## 0.3.6 (2026-11-11)

* New public logs: Qwen2.5-7B (d), 256 generations on NVIDIA A10, L40S, A100, H100, H200, RTX PRO 6000, L4 and B200. Every log has `ALL 8774afd4535d0cb7`. All 7 pairs against the A10 log are identical (37,800 rows each, including the checked prompt positions).
* The well-formedness check on an optional legacy field no longer applies a fixed upper limit. Log format unchanged; existing logs and hashes are unaffected.

## 0.3.5 (2026-11-11)

* Documentation cleanup.

## 0.3.4 and earlier

See the GitHub releases.
