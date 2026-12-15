# idemcore-verifier

[![verify](https://github.com/idemcore/idemcore-verifier/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/idemcore/idemcore-verifier/actions/workflows/verify.yml)

[![GitHub stars](https://img.shields.io/github/stars/idemcore/idemcore-verifier?style=flat)](https://github.com/idemcore/idemcore-verifier/stargazers)

If you find this useful, please star the repo.

Questions, ideas and reports of your own bit-match runs are welcome in [Discussions](https://github.com/idemcore/idemcore-verifier/discussions). Please report bugs in [Issues](https://github.com/idemcore/idemcore-verifier/issues).

**Check, without trusting us, that two machines produced bit-identical LLM inference.**

Project site: <https://idemcore.net>

Idemcore is an inference engine where the same model, prompt, and
settings give the *same bits* on an x86 laptop, an ARM phone, NVIDIA GPUs from Turing to Blackwell,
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

## Reproduce it yourself

You need `git` and Python ≥ 3.9. No GPU, no model and no third-party package.

```sh
# 1. get the verifier and the sample logs
git clone https://github.com/idemcore/idemcore-verifier.git
cd idemcore-verifier

# 2. optional: a clean virtual environment and the `idemcore-verify` command
python3 -m venv .venv && . .venv/bin/activate
pip install .

# 3. recompute every published CHAIN and re-check every published pair
python3 -m idemcore_verify samples        # same as: make verify  or  sh verify_samples.sh

# 4. check one pair yourself: two independent runs of Qwen2.5-7B 4-bit
python3 -m idemcore_verify compare samples/qwen2.5-7b-int4-g/x86_64.log \
                                   samples/qwen2.5-7b-int4-g/x86_64_run2.log

# 5. the unit tests, including a tamper test
python3 -m unittest discover -s tests
```

Expected output of step 3 on a clone of `main` (tag `v0.4.0`, which matches
PyPI 0.4.0, has 122 logs and 109 pairs):

```
checked 235 logs (998935 rows) and 234 pairs
PASS: every published CHAIN recomputes and every pair is bit-identical
```

and of step 4:

```
OK   samples/qwen2.5-7b-int4-g/x86_64.log: format v2, 512 positions, CHAIN cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d (recomputed cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d)
OK   samples/qwen2.5-7b-int4-g/x86_64_run2.log: format v2, 512 positions, CHAIN cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d (recomputed cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d)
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

#### Check the receipt against its log (r6-draft receipts, draft)

Receipts with `receipt_version: "r6-draft"` commit to the answer's format v2 log:
`log_format` is `idemcore-log/v2` and `log_chain` is that log's `CHAIN`. The `receipt`
command checks the receipt's fields, re-checks the log, and confirms that `log_chain`
equals the recomputed `CHAIN` and that the log covers `prompt_tokens + output_tokens`
positions. It accepts the API response of `GET /v1/receipts/{id}/log` or a public share
link response as one file:

```sh
curl -s "https://api.idemcore.net/v1/receipts/RECEIPT_ID/log" \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" > answer.json
python3 -m idemcore_verify receipt answer.json
# or: python3 -m idemcore_verify receipt receipt.json answer.log
```

With `--key key.jwk.json` (a public key from `GET /v1/keys`) it also checks the
Ed25519 signature. That check needs the `cryptography` package
(`pip install 'idemcore-verify[receipt]'`). If `--key` is given and the package is
missing, the command prints an error and exits non-zero; it never prints `OK`.
Without `--key` it prints `signature not checked` and still reports the field and
log checks. The r6 receipt format is a draft and may still change.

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
   (e.g. 128 CPU positions against a 512-position GPU run).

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
| Qwen2.5-0.5B, 8-bit | x86-64 CPU | NVIDIA T4 | 3260 | identical | in `samples/` |
| Qwen2.5-0.5B, 8-bit | x86-64 CPU | Galaxy Z Fold5 (Android) | 3260 (full run) and 240 | identical | in `samples/` |
| Qwen2.5-0.5B, 8-bit | x86-64 CPU | Galaxy Z Fold5 | 3260 (full run) and 240 | identical | in `samples/` |
| Qwen2.5-0.5B, 8-bit | x86-64 CPU | Windows 11 ARM64 laptop (Snapdragon X Plus): CPU, and | 240 (CPU and GPU), 3260 (GPU) | identical | in `samples/` |
| Qwen2.5-0.5B, 8-bit | x86-64 CPU | AMD Instinct MI350X (measured 2026-11-22) | 3260 | identical | in `samples/` |
| Qwen2.5-7B, 8-bit | x86-64 CPU | NVIDIA A10 | 512 | identical | in `samples/` |
| Qwen2.5-7B, 8-bit | x86-64 CPU | Galaxy Z Fold5 (Android) | 64 (prefix) | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (g) | x86-64 CPU | Windows 11 ARM64 laptop (Snapdragon X Plus) | 128 (prefix) | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (g) | x86-64 CPU | NVIDIA A10 | 512 | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (g) | x86-64 CPU | AMD Instinct MI350X (measured 2026-11-22) | 512; batched W128 B = 1–64 (5 logs), every row of every stream against the x86-64 CPU log | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (g) | x86-64 CPU | Galaxy Z Fold5 (Android), 3 runs | 128 (prefix) | identical | in `samples/` |
| Qwen2.5-0.5B, 8-bit | x86-64 CPU | x86-64 CPU, independent second run | 3260 and 240 | identical | in `samples/` |
| Qwen2.5-7B, 8-bit | x86-64 CPU | x86-64 CPU, independent second run | 512 | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (g) | x86-64 CPU | x86-64 CPU, independent second run | 512 | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (g) | x86-64 CPU | NVIDIA A10G and A10, batched B = 1–64, shuffled and staggered (40 logs) | every row of every stream | identical | in `samples/` |
| gpt-oss-20b (MoE) | x86-64 CPU | NVIDIA L40S | 512 | identical | in `samples/` |
| gpt-oss-120b (MoE) | x86-64 CPU | NVIDIA H100 | 512 | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (h) | x86-64 CPU and NVIDIA H100 | NVIDIA H200, A100, B200, L4, RTX PRO 6000, GeForce RTX 3090, RTX 4090, RTX 5090 | 64 per GPU; batched B = 8–128 (29 logs), every row of every stream against the x86-64 CPU log | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (h) | NVIDIA H100 | AMD Instinct MI350X (measured 2026-11-22) | 64; batched B = 8–128 (4 logs), every row of every stream against the H100 log | identical | in `samples/` |
| Qwen2.5-7B, 4-bit (h), 256 generations (temperature 0.7, top-k 50, top-p 0.90, 128 new positions) | NVIDIA A10 | NVIDIA L40S, A100, H100, H200, RTX PRO 6000, L4, B200 | 37,800 rows per GPU (prompt positions and 128 new positions); every log has the same `CHAIN` | identical | in `samples/` |
| Idemcore 27B | NVIDIA A100 | NVIDIA H200, GeForce RTX 3090, RTX 5090 | 3 test sets, 5120 positions per GPU | identical | in `samples/` |
| Idemcore 27B | NVIDIA A100, H200, GeForce RTX 3090, RTX 5090 | AMD Instinct MI350X (measured 2026-11-22) | 3 test sets, 5120 positions | identical | in `samples/` |
| Idemcore 35B (MoE) | NVIDIA A100 | AMD Instinct MI350X (measured 2026-11-22) | 3 test sets, 5120 positions | identical | in `samples/` |
| Qwen3.8-27B, N1 v1.0 engine (measured 2026-12-04) | NVIDIA H100 | NVIDIA H200, A100, RTX PRO 6000 Blackwell, GeForce RTX 5090, B200, L40S | 424 per GPU (n1-27b-424, 8 payloads) | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | Galaxy Z Fold5 | Galaxy Z Fold5 and; Windows 11 ARM64 laptop (Snapdragon X Plus): CPU, and | 881 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | x86-64 CPU (host reference run) | AWS Trainium (trn1) | 105, 110, 472, 480 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | x86-64 CPU (host reference run) | NVIDIA A10G (AWS g5) | 105, 110, 472, 480 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | x86-64 CPU (host reference run) | AWS Inferentia2 (inf2), core 0 and core 1 | 2040, 2048 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 CPU (host reference run) | AWS Trainium (trn1) | 1416, 1464 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 CPU (host reference run) | AWS Inferentia2 (inf2) | 3024, 3072 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | NVIDIA L4 (AWS g6) | NVIDIA A10G (AWS g5) and NVIDIA L40S (AWS g6e), 3 test sets each | 45, 53, 57 | identical | in `samples/` |
| Qwen2.5-1.5B (N1) | Galaxy Z Fold5 | Google Cloud TPU v5e (batch 1, 8, 16) and v6e (batch 1, 8, 16, 64) | 881 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 CPU (host reference run), test set A teacher-forced | Google Cloud TPU v5e (batch 8, 32) and v6e (batch 8 to 256) | 107 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | x86-64 CPU (host reference run), test set A greedy 16 | Google Cloud TPU v5e (batch 8, 32) and v6e (batch 8 to 256) | 155 | identical | in `samples/` |
| Qwen2.5-7B-Instruct (N1) | Google Cloud TPU v5e | Google Cloud TPU v6e, set A greedy 16, batch 8 to 256 | 155 | identical | in `samples/` |

N1 on more chips (measured 2026-12-11 to 2026-12-14): The TPU results are checked against pinned digests and per-position logs are published for them (see the table above). No speed is claimed.

Details per file: [samples/MANIFEST.md](https://github.com/idemcore/idemcore-verifier/blob/main/samples/MANIFEST.md).

**Batched GPU serving.** With batched GPU serving, Qwen2.5-7B 4-bit
on an NVIDIA A10G serves up to 64 concurrent streams, and every stream's
per-position hashes match a single-stream x86-64 run at batch sizes 1, 8, 16, 32
and 64, including shuffled slot order and staggered joins (0 mismatches).
The same holds on an NVIDIA A10. Details and caveats:
[RESULTS.md](https://github.com/idemcore/idemcore-verifier/blob/main/RESULTS.md#2-phone-runs-and-batched-serving).
The batched logs are in `samples/batched/` in format v2.

## Verified hardware

Chips and devices on which the N1 engine produced output bit-identical to the pinned reference, with the logs in this repository. Bit-exactness only; no speed is claimed. Details, scope and caveats are in each folder's README, in [EVIDENCE.md](EVIDENCE.md) and in the [paper](https://zenodo.org/records/25206867) (section 5.8).

| Vendor | Chip / device | Result | Logs and evidence |
|---|---|---|---|
| Intel | Xeon 6767P (Granite Rapids), CPU, 30 of 30 configurations | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/intel-xeon6-6767p-2026-12-15](evidence/intel-xeon6-6767p-2026-12-15) |
| Intel | Core Ultra 7 258V, CPU, Windows 11, 10 of 10 configurations | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/intel-core-ultra7-258v-2026-12-15](evidence/intel-core-ultra7-258v-2026-12-15) |
| Intel | Arc 140V GPU (integrated, Windows 11), 4 of 4 GPU runs | bit-identical to the CPU pins | phase logs and hashes, checked against pinned digests: [evidence/intel-arc-140v-gpu-2026-12-15](evidence/intel-arc-140v-gpu-2026-12-15) |
| AWS | Graviton4 (c8g.xlarge) and Graviton3 (c7g.xlarge), Arm server CPUs, 24 of 24 runs on each | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/aws-graviton-2026-12-15](evidence/aws-graviton-2026-12-15) |
| Apple | M2, CPU | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/apple-m2-cpu-2026-12-14](evidence/apple-m2-cpu-2026-12-14) |
| Apple | M4, CPU | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/apple-m4-cpu-2026-12-15](evidence/apple-m4-cpu-2026-12-15) |
| Apple | M2, GPU | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/apple-m2-metal-2026-12-15](evidence/apple-m2-metal-2026-12-15) |
| Apple | M4, GPU | bit-identical | phase logs and hashes, checked against pinned digests: [evidence/apple-m4-gpu-metal-2026-12-15](evidence/apple-m4-gpu-metal-2026-12-15) |
| Apple | A15 Bionic (iPhone SE 3rd generation) and A18 Pro (iPhone 16 Pro), CPU | bit-identical | device-log verdict lines, checked against pinned digests: [evidence/apple-iphone-a15-a18pro-2026-12-15](evidence/apple-iphone-a15-a18pro-2026-12-15) |
| AMD | Radeon RX 7900 XTX (RDNA3, gfx1100), GPU | bit-identical | two small models: phase logs and hashes, checked against pinned digests: [evidence/amd-radeon-2026-12-15](evidence/amd-radeon-2026-12-15/rx7900xtx); Qwen2.5-1.5B: per-position log (881 positions), recomputed by the verifier: [evidence/amd-radeon-2026-12-15/rx7900xtx/qwen2.5-1.5b](evidence/amd-radeon-2026-12-15/rx7900xtx/qwen2.5-1.5b) |
| AMD | Radeon RX 9070 XT (RDNA4, gfx1201), GPU | bit-identical | two small models: phase logs and hashes, checked against pinned digests: [evidence/amd-radeon-2026-12-15](evidence/amd-radeon-2026-12-15/rx9070xt); Qwen2.5-1.5B: per-position log (881 positions), recomputed by the verifier: [evidence/amd-radeon-2026-12-15/rx9070xt/qwen2.5-1.5b](evidence/amd-radeon-2026-12-15/rx9070xt/qwen2.5-1.5b) |
| Google | Tensor G1, G2, G3, G4 (Pixel 6, 7, 8 Pro, 9), CPU | bit-identical | per-position log per phone, recomputed by `idemcore-verify samples`: [evidence/google-tensor-2026-12-15](evidence/google-tensor-2026-12-15) |
| Samsung | Exynos phones: Galaxy A25 5G, A54 5G, A56 5G, S23 FE, S24, CPU | bit-identical | per-position log per phone, recomputed by `idemcore-verify samples`: [evidence/samsung-exynos-2026-12-15](evidence/samsung-exynos-2026-12-15) |
| MediaTek | MT6891Z (Motorola edge 40), CPU | bit-identical | per-position log, recomputed by `idemcore-verify samples`: [evidence/mediatek-mt6891z-2026-12-15](evidence/mediatek-mt6891z-2026-12-15) |
| Qualcomm | Snapdragon 8 Gen 2 (Galaxy Z Fold5): CPU | bit-identical | per-position logs: [samples/n1-chips-2026-12/qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b), [EVIDENCE.md](EVIDENCE.md) |
| Qualcomm | Snapdragon X Plus (Windows 11 ARM64): CPU | bit-identical | per-position logs: [samples/n1-chips-2026-12/qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b), [EVIDENCE.md](EVIDENCE.md) |
| AMD | Instinct MI350X | bit-identical | per-position logs: [samples/](samples/), [EVIDENCE.md](EVIDENCE.md) |
| NVIDIA | T4, A10, A10G, L4, L40S, A100, H100, H200, B200, RTX PRO 6000, GeForce RTX 3090, RTX 4090, RTX 5090 (each on the workloads listed in [EVIDENCE.md](EVIDENCE.md)) | bit-identical | per-position logs: [samples/](samples/), [EVIDENCE.md](EVIDENCE.md); AWS A10G, L4, L40S: [samples/n1-chips-2026-12](samples/n1-chips-2026-12) |
| AWS | Trainium (trn1), Inferentia2 (inf2) | bit-identical | per-position logs: [qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b), [qwen2.5-7b](samples/n1-chips-2026-12/qwen2.5-7b) |
| Google | Cloud TPU v5e | bit-identical | per-position logs: [qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v5e), [qwen2.5-7b](samples/n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v5e); verdicts, pins and checksums: [evidence/google-tpu-v5e-2026-12-15](evidence/google-tpu-v5e-2026-12-15) |
| Google | Cloud TPU v6e | bit-identical | per-position logs: [qwen2.5-1.5b](samples/n1-chips-2026-12/qwen2.5-1.5b/google-cloud-tpu-v6e), [qwen2.5-7b](samples/n1-chips-2026-12/qwen2.5-7b/google-cloud-tpu-v6e); verdicts, pins and checksums: [evidence/google-tpu-v6e-2026-12-15](evidence/google-tpu-v6e-2026-12-15) |
| AMD | Instinct MI300X and MI350X (Qwen3.8-27B, N1 v1.0) | bit-identical to the pinned reference | per-position logs: [424-position set](samples/n1-v1.0-qwen3.8-27b) (equal to the NVIDIA H100 log), [qual512 set, 4096 positions](samples/n1-v1.0-qwen3.8-27b-qual512) |

Notes:

* Rows with per-position format v2 logs can be checked with the verifier (`make verify` recomputes everything in [samples/](samples/)). The Apple M2, Apple M4, Apple iPhone (A15, A18 Pro), Intel Xeon 6, Intel Core Ultra 7 258V, Intel Arc 140V and AWS Graviton folders, and the AMD Radeon folders for the two small models, hold phase logs, hashes and verdicts, not per-position logs; each folder's README says how to compare them with the pinned values.
* Scope differs by row: model, workload and number of devices are given in the linked README or in [EVIDENCE.md](EVIDENCE.md). Chips not listed here have not been measured.
* All product and company names are trademarks of their respective owners. This repository is not affiliated with, endorsed by or sponsored by any of them; names are used to identify the hardware that was tested.

## Methodology

* How the results were measured (workloads, baselines, quality):
  [METHODOLOGY.md](https://github.com/idemcore/idemcore-verifier/blob/main/METHODOLOGY.md).
* Results and their caveats: [RESULTS.md](https://github.com/idemcore/idemcore-verifier/blob/main/RESULTS.md); every hash, per device,
  workload and batch size: [EVIDENCE.md](https://github.com/idemcore/idemcore-verifier/blob/main/EVIDENCE.md).

## Paper

Don Wick, *Idemcore: Bit-Identical LLM Inference across Phones, Laptops and
Datacenter GPUs, with Open Verification Logs*, preprint version 1.5, Zenodo,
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

## License

Apache-2.0 for everything in this repository (verifier, spec, methodology,
sample logs). See [LICENSE](https://github.com/idemcore/idemcore-verifier/blob/main/LICENSE). Idemcore's inference engine and model
files are proprietary and are not covered by this license.

Contact: Don Wick — don.wick@idemcore.net · Website: <https://idemcore.net>
· Security reports: [SECURITY.md](https://github.com/idemcore/idemcore-verifier/blob/main/SECURITY.md) · Mismatch reports: open an
issue with the "Hash mismatch" template.

Copyright 2026 Don Wick.
