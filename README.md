# idemcore-verifier

[![verify](https://github.com/idemcore/idemcore-verifier/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/idemcore/idemcore-verifier/actions/workflows/verify.yml)

[![GitHub stars](https://img.shields.io/github/stars/idemcore/idemcore-verifier?style=flat)](https://github.com/idemcore/idemcore-verifier/stargazers)

If you find this useful, please star the repo.

Questions, ideas and reports of your own bit-match runs are welcome in [Discussions](https://github.com/idemcore/idemcore-verifier/discussions). Please report bugs in [Issues](https://github.com/idemcore/idemcore-verifier/issues).

**Check, without trusting us, that two machines produced bit-identical LLM inference.**

Project site: <https://idemcore.net>

Idemcore is an inference engine where the same model, prompt, and
settings give the *same bits* on an x86 laptop, an ARM phone, NVIDIA chips from Turing to Blackwell,
and an AMD Instinct MI350X. At every position it scores or generates, it emits
two digests of its output at that position. A run log is a list of these
digests plus one chained digest, all SHA-256 (format v2, `CHAIN` line).

This repository is the **open half** of Idemcore:

* the log format and hash protocol ([SPEC.md](https://github.com/idemcore/idemcore-verifier/blob/main/SPEC.md)),
* a small, dependency-free Python verifier (`idemcore_verify/`),
* the measurement methodology ([METHODOLOGY.md](https://github.com/idemcore/idemcore-verifier/blob/main/METHODOLOGY.md)),
* raw per-position logs in format v2 (`samples/`) and the results table
  ([RESULTS.md](https://github.com/idemcore/idemcore-verifier/blob/main/RESULTS.md)).

The inference engine itself is not in this repository and is not open source.
You do not need it to check a claim: the verifier only needs two logs.

## Unified 12-Peak Zero-GPU WASM Verifier & Lean 4 Spec (v4.0.0)

`idemcore-verifier v4.0.0` unifies offline verification across **all 12 Idemcore peaks**, **9/9 live Zenodo preprints**, and **6/6 live IETF Internet-Drafts** in a single zero-import WebAssembly verifier (`zk-poe-wasm-v2/idemcore_zk_poe_m5_wasm.wasm`, `825,137 B`, SHA-256 `6edae6294402c588b605bb4de83bcdc24111c1117198fc818236bd8f6e6a3006`) backed by **132 machine-checked Lean 4 theorems** (`0 sorry`, `0` custom axioms):

- **Peak #7 v2 — ZK-Compliance 28/28L (`IDEMZUNC` v2 / `IDEMZUNP` v2):** all 28/28 layers of unmodified stock `Qwen3-1.7B`, 4/4 0-bit parity `NVIDIA H100 == AMD Instinct MI300X`, 40/40 WASM tamper rejections, 22 Lean 4 theorems ([Paper #7 v2.0](https://doi.org/10.5281/zenodo.25868158)).
- **Peak #8 v2 — ZK-Multimodal 27/27 ViT + 48/48 MoE (`ZMUL` v3 / `ZMUP` v3):** unmodified stock `Qwen3-VL-30B-A3B`, 225 B policy, 3.69 MiB / 4.96 MiB proof bundles, 30/30 WASM tamper rejections, 19 Lean 4 theorems ([Paper #8 v2.0](https://doi.org/10.5281/zenodo.25869619)).
- **Peak #10 v2 — ZK-KV-Cache O(1) 310/310 tensors (`IDEMZKV1` v2 / `IDEMZKVP` v2):** unmodified stock `Qwen3-1.7B`, 103 B policy, strict O(1) proof size `69,632 B` / `88,064 B` for `T=16==64==128`, 12/12 0-bit parity `CPU == NVIDIA H100 == AMD Instinct MI300X`, 3.4–4.8 ms browser WASM, 108/108 tamper rejections, 20 Lean 4 theorems ([Paper #6 v2.0](https://doi.org/10.5281/zenodo.25871214)).
- **Peak #11 v4 — ZK-PrivateWeights Zero-Gap 310/310 tensors (`ZPRW` v4 / `ZPRP` v4):** unmodified stock `Qwen3-1.7B`, 160 B policy, `27,436,047 B` / `35,548,051 B` receipts, `zero_weight_leak = true`, 4/4 0-bit parity `NVIDIA H100 == AMD Instinct MI300X`, 38/38 WASM rejections, 27 Lean 4 theorems ([Paper #9 v1.0](https://doi.org/10.5281/zenodo.25885847)).
- **Peak #12 — ZK-Video+Control (`ZMVC` v1 / `ZMVP` v1):** 4 frames x 27 ViT + 48/48 MoE + 6 safety gates on stock `Qwen3-VL-30B-A3B`, `4,820,129 B` / `6,410,543 B` bundles, 4/4 0-bit parity `NVIDIA H100 == AMD Instinct MI300X`, 36/36 WASM rejections, 7 Lean 4 theorems.

### Live IETF Internet-Drafts (6 Layers) & Zenodo Preprints (9 Papers)

| Layer | IETF Internet-Draft | Companion Zenodo DOI(s) |
|---|---|---|
| Layer 1 | [draft-wick-ai-cross-silicon-handoff-00](https://datatracker.ietf.org/doc/draft-wick-ai-cross-silicon-handoff/00/) | Paper #3: [10.5281/zenodo.25834406](https://doi.org/10.5281/zenodo.25834406) |
| Layer 2 | [draft-wick-ai-training-receipt-01](https://datatracker.ietf.org/doc/draft-wick-ai-training-receipt/01/) | Paper #2: [10.5281/zenodo.25773216](https://doi.org/10.5281/zenodo.25773216), Paper #7 v2.0: [10.5281/zenodo.25868158](https://doi.org/10.5281/zenodo.25868158) |
| Layer 3 | [draft-wick-ai-inference-receipt-03](https://datatracker.ietf.org/doc/draft-wick-ai-inference-receipt/03/) | Paper #1 v1.5: [10.5281/zenodo.25206867](https://doi.org/10.5281/zenodo.25206867) (concept [23851128](https://doi.org/10.5281/zenodo.23851128)) |
| Layer 4 | [draft-wick-ai-zk-execution-proof-03](https://datatracker.ietf.org/doc/draft-wick-ai-zk-execution-proof/03/) | Paper #4 v3.0: [10.5281/zenodo.25864657](https://doi.org/10.5281/zenodo.25864657), Paper #6 v2.0: [10.5281/zenodo.25871214](https://doi.org/10.5281/zenodo.25871214), Paper #9 v1.0: [10.5281/zenodo.25885847](https://doi.org/10.5281/zenodo.25885847) |
| Layer 5 | [draft-wick-ai-agent-trajectory-proof-00](https://datatracker.ietf.org/doc/draft-wick-ai-agent-trajectory-proof/00/) | Paper #5 v1.0: [10.5281/zenodo.25864690](https://doi.org/10.5281/zenodo.25864690) |
| Layer 6 | [draft-wick-ai-multimodal-physical-proof-00](https://datatracker.ietf.org/doc/draft-wick-ai-multimodal-physical-proof/00/) | Paper #8 v2.0: [10.5281/zenodo.25869619](https://doi.org/10.5281/zenodo.25869619) |

```sh
cd zk-poe-wasm-v2
sha256sum -c SHA256SUMS
node verify_m55_wasm.mjs zk-recursive vectors-v4/ivc_n1024_128bit_zrec.bin vectors-v4/ivc_n1024_128bit_zrep.bin ./idemcore_zk_poe_m5_wasm.wasm 1
node verify_m55_wasm.mjs zk-agent vectors-v3/banking_4step.zagt vectors-v3/banking_policy.zagp ./idemcore_zk_poe_m5_wasm.wasm 1
```

## Layer-4 ZK-PoE v3 & Layer-5 ZK-Agent Unified WASM Verifier (v3.0.0)

Verify Layer-4 execution proofs ([draft-wick-ai-zk-execution-proof-02](https://datatracker.ietf.org/doc/draft-wick-ai-zk-execution-proof/02/)) and Layer-5 agent trajectories ([draft-wick-ai-agent-trajectory-proof-00](https://datatracker.ietf.org/doc/draft-wick-ai-agent-trajectory-proof/00/)) offline with **zero GPU** using the unified zero-import WebAssembly verifier (`408.8 KiB`, SHA-256 `b2626746e564dee54c74d6035a4e5000ca56452a0c065be577184e6ef4215a17`) and Lean 4 formal specification (**21 theorems**, `0 sorry`):

- **Layer-4 ZK-PoE v3:** sub-second batched proving on unmodified stock 48-layer `Qwen/Qwen3-30B-A3B` (`0.996 s/step` 8-step, `0.851 s/step` 16-step on AMD Instinct MI300X), 48-layer Zero-Leak Private MoE single & 8-step batched (`1.354 MiB/step`, 0 public expert indices), opt-in `128-bit` proven Johnson soundness (`Q=68, pow_bits=26`), and cross-architecture Dense `Qwen/Qwen3-1.7B` (28 layers) — all 9/9 bundles 0-bit identical across AWS NVIDIA H100 and AMD Instinct MI300X.
- **Layer-5 ZK-Agent (`ZAGT` v1 / `ZAGP` v1):** end-to-end 4-step regulated banking wire-transfer Proof-of-Trajectory binding Ed25519 zkTLS selective disclosure, embedded `Idemcore-ZK-PoE` step proofs, and 6 banking policy invariants (`44.2 ms` median in Headless Chromium WASM, 0 leaked secrets, 9/9 adversarial tampers rejected).

```sh
cd zk-poe-wasm-v2
sha256sum -c SHA256SUMS
node verify_m55_wasm.mjs single vectors-v3/v3_dense_qwen3_17b_single_bundle.bin vectors-v3/v3_dense_qwen3_17b_single_policy.bin ./idemcore_zk_poe_m5_wasm.wasm 3
node verify_m55_wasm.mjs zk-agent vectors-v3/banking_4step.zagt vectors-v3/banking_policy.zagp ./idemcore_zk_poe_m5_wasm.wasm 3
```

## ZK Proof-of-Execution WASM Verifier (v2.0.0)

Verify Layer-4 execution proofs for [draft-wick-ai-zk-execution-proof-00](https://datatracker.ietf.org/doc/draft-wick-ai-zk-execution-proof/00/) directly on unmodified stock `Qwen/Qwen3-30B-A3B` (30.5B total / 3.3B active) in Node.js or any modern web browser with **zero GPU** using the standalone zero-import WebAssembly verifier (`258.5 KiB`) and caller-pinned `TrustedPolicy (IDEMPOL1)`:

```sh
cd zk-poe-wasm-v2
sha256sum -c SHA256SUMS
node verify_m55_wasm.mjs single vectors/single_qwen3_stock_bundle.bin vectors/single_qwen3_stock_policy.bin ./idemcore_zk_poe_m5_wasm.wasm 5
node verify_m55_wasm.mjs batched vectors/batched_qwen3_stock_bundle.bin vectors/batched_qwen3_stock_policy.bin ./idemcore_zk_poe_m5_wasm.wasm 5
```

See [zk-poe-wasm-v2/README.md](zk-poe-wasm-v2/README.md) for the standalone static Live Browser Verifier (`index.html`), verified SHA-256 digests (`d67ad15f…` H100 == MI300X 0-bit identical single-token bundle; `cc2d41c2…` 8-step full-prefill+decode batched bundle), and `N1`–`N12` tamper checks.

## Cross-Silicon Handoff (v1.2.0)

Verify receipts for [draft-wick-ai-cross-silicon-handoff-00](https://datatracker.ietf.org/doc/draft-wick-ai-cross-silicon-handoff/00/) offline, together with the public evidence bundle:

    python3 evidence/cross-silicon-handoff-v1/verify_bundle.py

The [cross-silicon evidence bundle](evidence/cross-silicon-handoff-v1/README.md) keeps the recorded live Qwen3-30B-A3B training job separate from the synthetic canonical test vectors, including negative cases NV-1 through NV-6. To check an individual receipt, run `python3 -m idemcore_verify cross-silicon receipt.json`.

## Reproduce it yourself

You need `git` and Python ≥ 3.9. No accelerator, no model and no third-party package.

```sh
# 1. get the verifier and the sample logs
git clone https://github.com/idemcore/idemcore-verifier.git
cd idemcore-verifier

# 2. optional: a clean virtual environment and the `idemcore-verify` command
python3 -m venv .venv && . .venv/bin/activate
pip install .

# 3. recompute every published CHAIN and re-check every published pair
python3 -m idemcore_verify samples        # same as: make verify  or  sh verify_samples.sh

# 4. check one pair yourself: two independent runs of Qwen2.5-7B (b)
python3 -m idemcore_verify compare samples/qwen2.5-7b-b/x86_64.log \
                                   samples/qwen2.5-7b-b/x86_64_run2.log

# 5. the unit tests, including a tamper test
python3 -m unittest discover -s tests
```

Expected output of step 3 on a clone of `main` (tag `v0.4.0`, which matches
PyPI 0.4.0, has 122 logs and 109 pairs):

```
checked 313 logs (1414030 rows) and 334 pairs
PASS: every published CHAIN recomputes and every pair is bit-identical
```

and of step 4:

```
OK   samples/qwen2.5-7b-b/x86_64.log: format v2, 512 positions, CHAIN cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d (recomputed cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d)
OK   samples/qwen2.5-7b-b/x86_64_run2.log: format v2, 512 positions, CHAIN cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d (recomputed cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d)
MATCH: 512/512 positions identical (mode exact; only-in-ref 0, only-in-cand 0)
```

Step 3 recomputes every published `CHAIN` in
[samples/HASHES.tsv](https://github.com/idemcore/idemcore-verifier/blob/main/samples/HASHES.tsv) from the shipped logs and re-checks
every pair in [samples/PAIRS.tsv](https://github.com/idemcore/idemcore-verifier/blob/main/samples/PAIRS.tsv). To prove the check is not a rubber
stamp, edit any hex digit in a log and run it again: the chain breaks.

`idemcore-verify samples` looks for `./samples` in the current directory; run
it from the repository root, or pass `--dir path/to/samples`. `make` is not
required; every `make` target is a one-line Python command.

### Check a live answer from api.idemcore.net

The hosted API (`https://api.idemcore.net/v1`, OpenAI-compatible) attaches a
receipt to every answer, and `GET /v1/receipts/{id}/log` returns that answer's
per-position log; `?log_format=v2` returns its format v2 form, which this
verifier checks. Access
needs an API key: sign in to the console at
<https://console.idemcore.net/#/login> and create one. With a key, save the
log and run:

```sh
curl -s "https://api.idemcore.net/v1/receipts/RECEIPT_ID/log?log_format=v2" \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" | jq -r .log_text > answer.log
python3 -m idemcore_verify check answer.log
python3 -m idemcore_verify compare answer.log your_rerun.log
```

#### Check the receipt against its log (r6-draft receipts)

The `receipt` command checks r6-draft receipts. `--experimental-r6` is still accepted for
compatibility with earlier versions but is no longer required.

Receipts with `receipt_version: "r6-draft"` commit to the answer's format v2 log:
`log_format` is `idemcore-log/v2` and `log_chain` is that log's `CHAIN`. The `receipt`
command checks the receipt's fields, re-checks the log, and confirms that `log_chain`
equals the recomputed `CHAIN` and that the log covers `prompt_tokens + output_tokens`
positions. It accepts the API response of `GET /v1/receipts/{id}/log` or a public share
link response as one file:

```sh
curl -s "https://api.idemcore.net/v1/receipts/RECEIPT_ID/log" \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" > answer.json
python3 -m idemcore_verify receipt answer.json --key key.jwk.json
# or: python3 -m idemcore_verify receipt receipt.json answer.log --key key.jwk.json
```

`--key key.jwk.json` checks the Ed25519 signature. That check needs the `cryptography`
package (`pip install 'idemcore-verify[receipt]'`). If `--key` is given and the package is
missing, the command prints an error and exits non-zero; it never prints `OK`.

Without `--key` the signature cannot be checked, so the command fails closed: it prints
`FAIL ... signature not checked` and exits 1. To check the fields and the log without the
signature, pass `--structural-only` (alias `--skip-signature`). The result is then printed as
`UNVERIFIED (signature not checked)`, never as `OK`, and `--json` reports
`"status": "UNVERIFIED"` and `"signature_verified": false`.

`--disclosure disclosure.json` also checks disclosed `messages`, `output_token_ids` or
`output_text` (plus `salt` for a `hash_only` receipt) against the receipt's commitments.

Every test vector, with its command and expected result, is listed in
[tests/vectors/INDEX.md](tests/vectors/INDEX.md), including negative vectors (tampered
signature, tampered output hash, tampered log chain, tampered log, wrong public key) and
disclosure vectors.

The production receipt-signing public key (`kid` `ed25519:2fab59995ac55e4f`) is published on
<https://idemcore.net/specs/receipt-log-hashchain> (section "Public key set") and bundled in
the public SDKs. `GET https://api.idemcore.net/v1/keys` currently requires an API key.

#### Warnings (transition profile, 0.5 line)

A few stricter rules are accepted with a warning in the 0.5 line and rejected from
1.0.0. The result lists each warning, starting with its id; `--json` has them under
`warnings`, and `--strict` turns a warning into a failure (what 1.0.0 will do).

| id | rule |
|---|---|
| T-1 | an empty line in a log |
| T-2 | a log index above 2^53-1 |
| T-3 | a duplicate JSON key, or a whole number written with a fraction part or exponent (20.0) |
| T-4 | an empty receipt_id, model_id, engine_build or engine_version |
| T-5 | a negative variant |
| T-6 | a signature or key value that is not canonical base64url |
| T-7 | a public key set with no key |

Check a public key (or a key set) with `python3 -m idemcore_verify keys keys.json`: a
`kid` may be absent but must match the key when present, `x` is canonical base64url,
and a private member (d, p, q, dp, dq, qi, oth or k) makes the file invalid (its value is never printed).

### Install as a package

The verifier is published on PyPI as
[`idemcore-verify`](https://pypi.org/project/idemcore-verify/) (console script of
the same name):

```sh
pip install idemcore-verify
idemcore-verify --version
idemcore-verify check run.log
idemcore-verify compare reference.log candidate.log
```

To check an r6-draft receipt's Ed25519 signature (`idemcore-verify receipt --key`),
install the optional extra: `pip install 'idemcore-verify[receipt]'` (adds
`cryptography`). Checking logs does not need it.

The package contains only the verifier; the sample logs ship with this
repository.

Every published `CHAIN` and the re-issue status of earlier runs: [EVIDENCE.md](https://github.com/idemcore/idemcore-verifier/blob/main/EVIDENCE.md).

Requires Python ≥ 3.9, standard library only (plus the optional `receipt` extra
to check a signature).

## What the verifier checks

1. **Well-formedness** – the log is format v2: a `FORMAT idemcore-log/v2`
   line, position lines with four fields in canonical form, both digests
   SHA-256 (64 hex), no duplicate positions, exactly one `CHAIN` line.
2. **Chain integrity** – it recomputes `CHAIN` from the position lines;
   editing a single line breaks it. `CHAIN` can also be recomputed with
   `sha256sum` alone (see [SPEC.md](https://github.com/idemcore/idemcore-verifier/blob/main/SPEC.md)).
3. **Agreement** – it compares a candidate log against a reference log
   position by position, keyed by `(payload, position)`, and prints the first
   divergence (which position, which field). `--subset` allows a short spot check
   (e.g. 128 positions against a 512-position log).

A match on `h` means the two machines produced the **same output for the whole
vocabulary** at that position, not just the same top choice. A match on `hc`
means the second per-position hash, which covers the engine's choice
output, is also identical.

## Log format

`FORMAT idemcore-log/v2`: every per-position digest is SHA-256 (64 hex) and
the log ends with one `CHAIN` line, the SHA-256 over the format tag and every
position line. The chain covers positions, order and digests, and can be
recomputed without this tool:

```sh
(printf 'idemcore-log/v2\n'; grep -E '^[0-9]' run.log) | sha256sum
```

Example: [tests/vectors/v2_example.log](https://github.com/idemcore/idemcore-verifier/blob/main/tests/vectors/v2_example.log)
(synthetic test vector). Full text: [SPEC.md](https://github.com/idemcore/idemcore-verifier/blob/main/SPEC.md).

Logs in the earlier format (no `FORMAT` line, `ALL` chain line) are no
longer checked by this verifier; it reports them as not format v2. The
published runs have been re-issued as format v2 logs of the same runs; the
few that are not yet re-issued are listed in [EVIDENCE.md](https://github.com/idemcore/idemcore-verifier/blob/main/EVIDENCE.md).

## Published results

The last column says whether the format v2 log of that result is in
`samples/` today ([EVIDENCE.md](https://github.com/idemcore/idemcore-verifier/blob/main/EVIDENCE.md) has every `CHAIN`).

| Model | Reference | Candidate | Positions | Result | Format v2 log |
|---|---|---|---|---|---|
| Qwen2.5-0.5B (a) | x86-64 host | NVIDIA T4 | 3260 | identical | in `samples/` |
| Qwen2.5-0.5B (a) | x86-64 host | Galaxy Z Fold5 (Android) | 3260 (full run) and 240 | identical | in `samples/` |
| Qwen2.5-0.5B (a) | x86-64 host | Windows 11 ARM64 laptop (Snapdragon X Plus) | 240 and 3260 | identical | in `samples/` |
| Qwen2.5-0.5B (a) | x86-64 host | AMD Instinct MI350X (measured 2026-11-22) | 3260 | identical | in `samples/` |
| Qwen2.5-7B (a) | x86-64 host | NVIDIA A10 | 512 | identical | in `samples/` |
| Qwen2.5-7B (a) | x86-64 host | Galaxy Z Fold5 (Android) | 64 (prefix) | identical | in `samples/` |
| Qwen2.5-7B (b) | x86-64 host | Windows 11 ARM64 laptop (Snapdragon X Plus) | 128 (prefix) | identical | in `samples/` |
| Qwen2.5-7B (b) | x86-64 host | NVIDIA A10 | 512 | identical | in `samples/` |
| Qwen2.5-7B (b) | x86-64 host | AMD Instinct MI350X (measured 2026-11-22) | 512; multi-sequence W128 (5 logs), every row against the x86-64 host log | identical | in `samples/` |
| Qwen2.5-7B (b) | x86-64 host | Galaxy Z Fold5 (Android), 3 runs | 128 (prefix) | identical | in `samples/` |
| Qwen2.5-0.5B (a) | x86-64 host | x86-64 host, independent second run | 3260 and 240 | identical | in `samples/` |
| Qwen2.5-7B (a) | x86-64 host | x86-64 host, independent second run | 512 | identical | in `samples/` |
| Qwen2.5-7B (b) | x86-64 host | x86-64 host, independent second run | 512 | identical | in `samples/` |
| Qwen2.5-7B (b) | x86-64 host | NVIDIA A10G and A10, multi-sequence (40 logs) | every row | identical | in `samples/` |
| gpt-oss-20b (MoE) | x86-64 host | NVIDIA L40S | 512 | identical | in `samples/` |
| gpt-oss-120b (MoE) | x86-64 host | NVIDIA H100 | 512 | identical | in `samples/` |
| Qwen2.5-7B (c) | x86-64 host and NVIDIA H100 | NVIDIA H200, A100, B200, L4, RTX PRO 6000, GeForce RTX 3090, RTX 4090, RTX 5090 | 64 per device; multi-sequence (29 logs), every row against the x86-64 host log | identical | in `samples/` |
| Qwen2.5-7B (c) | NVIDIA H100 | AMD Instinct MI350X (measured 2026-11-22) | 64; multi-sequence (4 logs), every row against the H100 log | identical | in `samples/` |
| Qwen2.5-7B, (d), 256 generations | NVIDIA A10 | NVIDIA L40S, A100, H100, H200, RTX PRO 6000, L4, B200 | 37,800 rows per device (prompt and generated positions); every log has the same `CHAIN` | identical | in `samples/` |
| Idemcore 27B | NVIDIA A100 | NVIDIA H200, GeForce RTX 3090, RTX 5090 | 3 test sets, 5120 positions per device | identical | in `samples/` |
| Idemcore 27B | NVIDIA A100, H200, GeForce RTX 3090, RTX 5090 | AMD Instinct MI350X (measured 2026-11-22) | 3 test sets, 5120 positions | identical | in `samples/` |
| Idemcore 35B (MoE) | NVIDIA A100 | AMD Instinct MI350X (measured 2026-11-22) | 3 test sets, 5120 positions | identical | in `samples/` |
| Qwen3.8-27B, N1 v1.0 engine (measured 2026-12-04) | NVIDIA H100 | NVIDIA H200, A100, RTX PRO 6000 Blackwell, GeForce RTX 5090, B200, L40S | 424 per device (n1-27b-424, 8 payloads) | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | Galaxy Z Fold5 | Windows 11 ARM64 laptop (Snapdragon X Plus) | 881 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | x86-64 host (reference run) | AWS Trainium (trn1) | 105, 110, 472, 480 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | x86-64 host (reference run) | NVIDIA A10G (AWS g5) | 105, 110, 472, 480 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | x86-64 host (reference run) | AWS Inferentia2 (inf2) | 2040, 2048 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 host (reference run) | AWS Trainium (trn1) | 1416, 1464 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 host (reference run) | AWS Inferentia2 (inf2) | 3024, 3072 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | NVIDIA L4 (AWS g6) | NVIDIA A10G (AWS g5) and NVIDIA L40S (AWS g6e), 3 test sets each | 45, 53, 57 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | Galaxy Z Fold5 | Google Cloud TPU v5e and v6e | 881 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 host (reference run), test set A, part 1 | Google Cloud TPU v5e and v6e | 107 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 host (reference run), test set A, part 2 | Google Cloud TPU v5e and v6e | 155 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | Google Cloud TPU v5e | Google Cloud TPU v6e, set A, part 2 | 155 | identical | in `samples/` |

N1 on more chips (measured 2026-12-11 to 2026-12-14): The TPU results are checked against pinned digests and per-position logs are published for them (see the table above). No speed is claimed.

Details per file: [samples/MANIFEST.md](https://github.com/idemcore/idemcore-verifier/blob/main/samples/MANIFEST.md).

**Multi-sequence logs.** For Qwen2.5-7B (b) on an NVIDIA A10G, every sequence's
per-position hashes match a single-sequence x86-64 run (0 mismatches).
The same holds on an NVIDIA A10. Details and caveats:
[RESULTS.md](https://github.com/idemcore/idemcore-verifier/blob/main/RESULTS.md#2-phone-runs-and-multi-sequence-logs).
The multi-sequence logs are in `samples/multi-sequence/` in format v2.

## Verified hardware

Chips and devices on which the N1 engine produced output bit-identical to the pinned reference. Each evidence folder holds one summary file: chip, PASS, SHA-256 digests, reference digest, date and how to self-verify. Bit-exactness only; no speed is claimed. Details are in each folder's README, in [EVIDENCE.md](EVIDENCE.md) and in the [paper](https://zenodo.org/records/25206867) (section 5.8).

| Vendor | Chip / device | Result | Evidence |
|---|---|---|---|
| Intel | Xeon 6767P (Granite Rapids) | bit-identical | [evidence/intel-xeon6-6767p-2026-12-15](evidence/intel-xeon6-6767p-2026-12-15) |
| Intel | Core Ultra 7 258V | bit-identical | [evidence/intel-core-ultra7-258v-2026-12-15](evidence/intel-core-ultra7-258v-2026-12-15) |
| Intel | Arc 140V | bit-identical | [evidence/intel-arc-140v-gpu-2026-12-15](evidence/intel-arc-140v-gpu-2026-12-15) |
| AWS | Graviton4 and Graviton3 | bit-identical | [evidence/aws-graviton-2026-12-15](evidence/aws-graviton-2026-12-15) |
| Apple | M2 | bit-identical | [evidence/apple-m2-cpu-2026-12-14](evidence/apple-m2-cpu-2026-12-14), [evidence/apple-m2-metal-2026-12-15](evidence/apple-m2-metal-2026-12-15) |
| Apple | M4 | bit-identical | [evidence/apple-m4-cpu-2026-12-15](evidence/apple-m4-cpu-2026-12-15), [evidence/apple-m4-gpu-metal-2026-12-15](evidence/apple-m4-gpu-metal-2026-12-15) |
| Apple | A15 Bionic (iPhone SE 3rd generation) and A18 Pro (iPhone 16 Pro) | bit-identical | [evidence/apple-iphone-a15-a18pro-2026-12-15](evidence/apple-iphone-a15-a18pro-2026-12-15) |
| AMD | Radeon RX 7900 XTX and RX 9070 XT | bit-identical | [evidence/amd-radeon-2026-12-15](evidence/amd-radeon-2026-12-15) |
| Google | Tensor G1, G2, G3, G4 (Pixel 6, 7, 8 Pro, 9) | bit-identical | [evidence/google-tensor-2026-12-15](evidence/google-tensor-2026-12-15) |
| Samsung | Exynos phones: Galaxy A25 5G, A54 5G, A56 5G, S23 FE, S24 | bit-identical | [evidence/samsung-exynos-2026-12-15](evidence/samsung-exynos-2026-12-15) |
| MediaTek | MT6891Z (Motorola edge 40) | bit-identical | [evidence/mediatek-mt6891z-2026-12-15](evidence/mediatek-mt6891z-2026-12-15) |
| Qualcomm | Snapdragon 8 Gen 2 (Galaxy Z Fold5) | bit-identical | [samples/n1-chips-2026-12/qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b), [EVIDENCE.md](EVIDENCE.md) |
| Qualcomm | Snapdragon X Plus (Windows 11 ARM64) | bit-identical | [samples/n1-chips-2026-12/qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b), [EVIDENCE.md](EVIDENCE.md) |
| AMD | Instinct MI300X and MI350X | bit-identical | [samples/](samples/), [EVIDENCE.md](EVIDENCE.md) |
| NVIDIA | T4, A10, A10G, L4, L40S, A100, H100, H200, B200, RTX PRO 6000, GeForce RTX 3090, RTX 4090, RTX 5090 (each on the workloads listed in [EVIDENCE.md](EVIDENCE.md)) | bit-identical | [samples/](samples/), [EVIDENCE.md](EVIDENCE.md); AWS A10G, L4, L40S: [samples/n1-chips-2026-12](samples/n1-chips-2026-12) |
| AWS | Trainium (trn1), Inferentia2 (inf2) | bit-identical | [qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b), [qwen2.5-7b](samples/n1-chips-2026-12/qwen2.5-7b) |
| Google | Cloud TPU v5e | bit-identical | [evidence/google-tpu-v5e-2026-12-15](evidence/google-tpu-v5e-2026-12-15); [qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e), [qwen2.5-7b](samples/n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e) |
| Google | Cloud TPU v6e | bit-identical | [evidence/google-tpu-v6e-2026-12-15](evidence/google-tpu-v6e-2026-12-15); [qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e), [qwen2.5-7b](samples/n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e) |

Notes:

* Rows with per-position format v2 logs can be checked with the verifier (`make verify` recomputes everything in [samples/](samples/)). The evidence folders hold a summary only (chip, PASS, digests, date, self-check); each folder's README says how to compare a run with the pinned values.
* Scope differs by row: model, workload and number of devices are given in the linked README or in [EVIDENCE.md](EVIDENCE.md). Chips not listed here have not been measured.
* All product and company names are trademarks of their respective owners. This repository is not affiliated with or sponsored by any of them; names are used to identify the hardware that was tested.

## Methodology

* How the results were measured (workloads, baselines, quality):
  [METHODOLOGY.md](https://github.com/idemcore/idemcore-verifier/blob/main/METHODOLOGY.md).
* Results and their caveats: [RESULTS.md](https://github.com/idemcore/idemcore-verifier/blob/main/RESULTS.md); every hash, per device,
  workload: [EVIDENCE.md](https://github.com/idemcore/idemcore-verifier/blob/main/EVIDENCE.md).

## Paper

Don Wick, *Idemcore: Bit-Identical LLM Inference across Phones, Laptops and
Datacenter Hardware, with Open Verification Logs*, preprint version 1.5, Zenodo,
2026-12-15. DOI: [10.5281/zenodo.25206867](https://doi.org/10.5281/zenodo.25206867)
(all versions: [10.5281/zenodo.23851128](https://doi.org/10.5281/zenodo.23851128)).
Citation metadata: [CITATION.cff](https://github.com/idemcore/idemcore-verifier/blob/main/CITATION.cff).

## What this does **not** prove

* The logs are produced by our engine. A matching pair shows two runs agree;
  it does not prove *which* program produced them. To check a provider, re-run
  the same request on hardware you control (or ask a second party to) and
  compare logs.
* A digest log shows that two runs agree; on its own it does not prove which
  device produced a log or when.

## Acknowledgements

Thanks to the reviewers on [ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66) for their feedback on the inference receipt specification and on this verifier:

* [Tom Clancy (@tclancy)](https://github.com/tclancy) — test-vector structure, per-check coverage, hash manifest, and canonicalization / domain-separation negative cases.
* [@DarklinuxFr](https://github.com/DarklinuxFr) — early security engineering review covering key lifecycle, identity binding, developer tooling integration, and alignment with OpenSSF E2E Model Lifecycle Provenance / OMS conventions.
* [Kuang Mi (@kuangmi-bit)](https://github.com/kuangmi-bit) — canonical preimage bytes/digests, null vs. absent optional field semantics, and separating offline verification into signature validity, issuer key trust, and key trust at `issued_at`.
* [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) — negative cases for salted `prompt_hash`, duplicate `receipt_id`, and compromised-key rotation.
* [B.T (@taheri-h)](https://github.com/taheri-h) — sharing [prokura-network/prokura-verify](https://github.com/prokura-network/prokura-verify) (Apache-2.0), whose strict Ed25519 vectors surfaced the library-level small-order and non-canonical encoding gaps hardened in [#17](https://github.com/idemcore/idemcore-verifier/pull/17).

Per-vector attribution is recorded in [tests/vectors/INDEX.md](https://github.com/idemcore/idemcore-verifier/blob/main/tests/vectors/INDEX.md).

These credits record review feedback and suggestions only and do not imply endorsement.

## License

Apache-2.0 for everything in this repository (verifier, spec, methodology,
sample logs). See [LICENSE](https://github.com/idemcore/idemcore-verifier/blob/main/LICENSE). Idemcore's inference engine and model
files are proprietary and are not covered by this license.

Contact: dev@idemcore.net · Website: <https://idemcore.net>
· Security reports: [SECURITY.md](https://github.com/idemcore/idemcore-verifier/blob/main/SECURITY.md) · Mismatch reports: open an
issue with the "Hash mismatch" template.

Copyright 2026 Don Wick.

## Receiver-Reliance Appraisal (`v1.1.0`, Opt-In)

Starting in `v1.1.0` (additive on top of the pinned Zenodo v1.0 baseline commit `2cf910fa86b733fa2304fcdb2fc5c27847a0463c`), `idemcore-verify` includes an opt-in receiver-reliance appraisal module (`idemcore_verify/appraisal.py`, CLI `idemcore-verify appraise`) that stays strictly outside the issuer's signature (`signed_by_issuer: false`):

- Emits `issuer_verification` and the agreed 12-field unsigned `receiver_appraisal` record separately.
- Enforces deterministic precedence: `REFUSE > NOT_EVALUABLE > STALE > ESCALATE > ALLOW_CONDITIONAL > ALLOW`.
- Implements the explicit `C05 / V07 / V21` split (verified invalid signature under a trusted key -> `REFUSE`; missing key, missing `cryptography`, or unproven denial on an intact record -> `NOT_EVALUABLE`), mandatory `reviewer` + `deadline` for `ESCALATE`, and optional `training_provenance_ref` (`draft-wick-ai-inference-receipt-03` Section 7.4).
- Vendors Xinghua Zhao's (`ORCID: 0009-0001-0512-1237`) receiver-appraisal vectors verbatim under `vectors/receiver_appraisal/` with `SHA256SUMS.txt` and deterministic runner `python3 vectors/receiver_appraisal/run_appraisal_vectors.py`.


### Layer-4 ZK-PoE v2 (`v2.1.0` — `101.0-bit` Proven Johnson + Lean 4 Formal Spec)

`v2.1.0` additively upgrades `zk-poe-wasm-v2/` and adds `lean-verifier/` and `idemcore-verify zk-poe`:
- **`V2Soundness100Bit` (`Q=50, pow_bits=26`):** `101.0-bit` proven Johnson / `176.0-bit` conjectured soundness on unmodified 48-layer stock `Qwen/Qwen3-30B-A3B` (`30.5B` total / `3.3B` active MoE parameters, HF rev `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`), with 0-bit byte-for-byte parity between AWS NVIDIA H100 (`19.251 s` single, `<= 12 GiB` cap) and AMD Instinct MI300X (`8.108 s` single, `24.581 s` / `3.073 s/step` 8-step batched; non-commercial academic R&D; commercial Idemcore workloads run exclusively on AWS EC2).
- **Zero-GPU WASM (`310.5 KiB`):** backward-compatible with `v2.0.0` vectors and verifies `v2_single_101bit` (`77.6 ms`), `v2_batched_101bit` (`294.3 ms`), and `v2_private_exec_101bit` (`6.7 ms`) in Chromium WebAssembly.
- **Lean 4 formal soundness (`lean-verifier/`):** 11 machine-checked theorems (`0 sorry`, `0` custom axioms).
- **Scope:** full 48-layer stock bundles currently use position-first commitment while zero-public-expert-index Private MoE Routing + Active-Only + 32,768-token Paged KV are proven end-to-end with 3-vendor 0-bit parity in `V2ExecutionProof`; `< 1.0 s/step` on 48 layers awaits GPU-resident sumcheck.
