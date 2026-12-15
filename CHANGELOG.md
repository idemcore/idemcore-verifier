# Changelog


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
* `samples/HASHES.tsv` and `samples/PAIRS.tsv` list the twelve per-position format v2 logs of ten phones (Google Tensor G1 to G4 x4, Samsung Exynos x5, MediaTek MT6891Z x1) and two AMD Radeon GPUs, each paired with the Galaxy Z Fold5 log. These logs now live in `samples/n1-chips-2026-12/qwen2.5-1.5b/`. `idemcore-verify samples` reports 235 logs (998935 rows) and 234 pairs.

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
* README: absolute GitHub URLs so links work on PyPI; grammar on the GPU line;
  step 3 counts are for a clone of `main` (tag `v0.4.0` differs).

## Unreleased (samples, 2026-11-22)

* `samples/` adds format v2 logs from an AMD Instinct MI350X (measured 2026-11-22): Qwen2.5-0.5B 8-bit W3260, Qwen2.5-7B 4-bit (g) W512
  and batched W128 (B = 1–64), Qwen2.5-7B 4-bit (h) W64 and batched B = 8–128,
  and Idemcore 27B and 35B (MoE) short, eval and dec test sets. 27B matches
  the shared A100, H200, 3090 and 5090 set; 35B matches A100. Self-check:
  149 logs, 927,556 rows, 154 pairs. No code change.

## Unreleased (samples, 2026-11-21)

* `samples/` adds 6 format v2 logs: gpt-oss-20b x86-64 CPU W512 (same `CHAIN`
  as NVIDIA L40S), Galaxy Z Fold5 Qwen2.5-7B 8-bit first 64, and the
  Windows 11 ARM64 laptop (Snapdragon X Plus) 0.5B W240, W3260 and 7B 4-bit (g) first 128. Self-check: 128 logs,
  879,132 rows, 115 pairs. No code change.
* `samples/` adds the gpt-oss-120b x86-64 CPU W512 log (same `CHAIN` as
  NVIDIA H100, all 512 positions). Self-check: 129 logs, 879,644 rows,
  116 pairs. No code change.
* `samples/` adds the Galaxy Z Fold5 Qwen2.5-0.5B 8-bit W240 and
  W3260 logs (second device run) (same `CHAIN` as the x86-64 CPU). Self-check: 131 logs,
  883,144 rows, 118 pairs. No code change.

## 0.4.0 (2026-11-20)

* Format v2 only. The verifier checks `FORMAT idemcore-log/v2` logs
  (SHA-256 per position and `CHAIN`). Logs in the earlier format are
  reported as "not a format v2 log" and are no longer checked; use the
  re-issued format v2 log of the same run.
* `seal` command removed.
* `samples/` now holds format v2 logs: 11 x86-64 CPU logs (Qwen2.5-0.5B
  8-bit W3260 and W240, Qwen2.5-7B 8-bit W512 and first 64, Qwen2.5-7B
  4-bit (g) W512 and first 128, Qwen2.5-7B 4-bit (h) W64), each with an
  independent second run where available, and 7 pairs.
* `samples/` adds the re-issued format v2 GPU and phone logs: 106 NVIDIA GPU
  logs (37 single-stream, 69 batched, gzip-compressed) and 5 Galaxy Z Fold5
  CPU logs. Self-check: 122 logs, 874,688 rows, 109 pairs. Qwen2.5-7B 4-bit
  (g4) is withdrawn (model file no longer available). Still pending: see
  EVIDENCE.md.
* SPEC.md, README.md, EVIDENCE.md and RESULTS.md describe format v2 only.

## 0.3.7 (2026-11-20)

* New log format v2 (`idemcore-log/v2`), recommended for new logs: SHA-256
  for every per-position digest and a SHA-256 `CHAIN` line over the format
  tag and every position line (positions, order and digests). Canonical line
  form, so `CHAIN` can be recomputed with `sha256sum`. Batched v2 logs use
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

* New public logs: Qwen2.5-7B 4-bit (h), 256 generations (temperature 0.7, top-k 50, top-p 0.90, 128 new positions) on NVIDIA A10, L40S, A100, H100, H200, RTX PRO 6000, L4 and B200. Every log has `ALL 8774afd4535d0cb7`. All 7 pairs against the A10 log are identical (37,800 rows each, including the checked prompt positions).
* The well-formedness check on an optional legacy field no longer applies a fixed upper limit. Log format unchanged; existing logs and hashes are unaffected.

## 0.3.5 (2026-11-11)

* Documentation cleanup.

## 0.3.4 and earlier

See the GitHub releases.
