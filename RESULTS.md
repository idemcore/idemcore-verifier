# Results (2026-10-30)

All numbers below were measured by us and re-read from raw run logs. Method
details: [METHODOLOGY.md](METHODOLOGY.md). Anything we could not re-verify is
marked **unverified** and is not used as a headline number. Project site:
<https://idemcore.net>.

Verifier 0.4.0 checks format v2 logs only. The logs behind section 1 have
been re-issued in format v2; [EVIDENCE.md](EVIDENCE.md) lists them and the few
that are still pending, and `make verify` (or `python3 -m idemcore_verify samples`)
recomputes all of them and prints PASS or FAIL. Results whose logs are not yet
re-issued are results as measured, pending a format v2 log.

Section 2 covers phone runs and logs of several independent sequences. This
file reports correctness results only. Models are named by family and size;
variants (a) to (d) of one model are distinct published builds, and the folder
suffixes under `samples/` use the same letters.

## 1. Bit-exactness

Each row below was measured with both per-position hashes (`h` and `hc`)
identical at every compared position. Format v2 logs available now: see
[EVIDENCE.md](EVIDENCE.md).

| Model | Devices with identical hashes | Positions compared |
|---|---|---|
| Qwen2.5-0.5B-Instruct (a) | x86-64 host, NVIDIA T4, Windows 11 ARM64 (Snapdragon X Plus), Android (Galaxy Z Fold5, Snapdragon 8 Gen 2), AMD Instinct MI350X (measured 2026-11-22) | 3260 (T4, Fold5, MI350X; format v2 logs published); 240 and 3260 (Fold5 and Windows ARM64, format v2 logs published); the earlier 3260-position laptop run is a written record only, no raw log |
| Qwen2.5-7B-Instruct (a) | x86-64 host, NVIDIA A10, Galaxy Z Fold5 | 512 (A10), 64 (Fold5; format v2 log published) |
| Qwen2.5-7B-Instruct (b) | x86-64 host, NVIDIA A10, Galaxy Z Fold5, AMD Instinct MI350X (measured 2026-11-22) | 512 (A10, MI350X), 128 (Fold5); MI350X also has multi-sequence W128 logs |
| gpt-oss-20b (MoE) | x86-64 host, NVIDIA L40S | 512 |
| gpt-oss-120b (MoE) | x86-64 host, NVIDIA H100 | 512 |
| Qwen2.5-7B-Instruct (c) | NVIDIA H100, H200, A100, B200, L4, RTX PRO 6000, GeForce RTX 3090, RTX 4090, RTX 5090, AMD Instinct MI350X (measured 2026-11-22) | 64 per device; multi-sequence logs (chain digests equal across devices, including MI350X) |
| Qwen2.5-7B-Instruct (d), 256 generations | NVIDIA A10, L40S, A100, H100, H200, RTX PRO 6000, L4, B200 | 37,800 rows per device (prompt and generated positions); every log has the same chain digest |
| Idemcore 27B | NVIDIA A100, H200, GeForce RTX 3090, RTX 5090, and AMD Instinct MI350X (measured 2026-11-22; format v2 logs published) | 5120 per device (3 test sets); MI350X matches the shared A100, H200, 3090 and 5090 set |
| Idemcore 35B (MoE) | NVIDIA A100 and AMD Instinct MI350X (measured 2026-11-22; format v2 logs published) | 5120 (3 test sets); MI350X matches A100 |
| Qwen3.8-27B, N1 v1.0 engine (measured 2026-12-04) | NVIDIA H100, H200, A100, RTX PRO 6000 Blackwell, GeForce RTX 5090, B200, L40S (format v2 logs published) | 424 per device (n1-27b-424, 8 payloads); one `CHAIN` for all seven |

Qwen2.5-7B (b) on the Fold5 matches the x86 log on the first 128
positions (format v2 reference for these 128 positions: `CHAIN 9320ecc5…7d01`).

The 256-generation logs were run on eight devices; all eight give the same chain digest, and each of the seven pairs against the A10 log
is identical at 37,800/37,800 rows (prompt and generated positions). The L4 log is from
2026-11-11; the other seven are from 2026-11-10.

## 2. Phone runs and multi-sequence logs

Qwen2.5-7B (a) on the Galaxy Z Fold5: 64/64 positions bit-identical to x86
(format v2 log published).

Qwen2.5-7B (b) on the Fold5 (Samsung SM-F946B):
128/128 positions bit-identical to x86. In a later
session, two repeat runs on the Fold5 each matched x86 on all 128 positions with
the same chain digest.

Multi-sequence logs of Qwen2.5-7B (b) on an NVIDIA A10G (and A10): independent sequences, 512 teacher-forced positions each, both hashes computed
for every position of every sequence.

**Bit identity across sequences.** Every per-position
`h` and `hc` of every sequence matched the single-sequence x86-64 log
(0 mismatches). On the 128-position workload used for the
phone, the chain digest is the same as x86 and the Fold5. The logs (A10G and A10, 40 files) are in `samples/multi-sequence/` in format v2.

## 3. N1 on more chips (measured 2026-12-11 to 2026-12-15)

Same open verifier, same format v2 logs. The engine is N1. Each row compares
one log against a reference log from the x86-64 host (or, where stated,
against another published log).

| Model | Devices | Positions | Result |
|---|---|---|---|
| Qwen2.5-1.5B (N1) | Galaxy Z Fold5, Windows 11 ARM64 laptop (Snapdragon X Plus) | 881 | identical |
| Qwen2.5-1.5B (N1) | AWS Trainium (trn1) | 105, 110, 472, 480 | identical |
| Qwen2.5-1.5B (N1) | AWS Inferentia2 (inf2) | 2040, 2048 | identical |
| Qwen2.5-1.5B (N1) | NVIDIA A10G (AWS) | 105, 110, 472, 480 | identical |
| Qwen2.5-7B-Instruct (N1) | AWS Trainium (trn1) | 1416, 1464 | identical |
| Qwen2.5-7B-Instruct (N1) | AWS Inferentia2 (inf2) | 3024, 3072 | identical |
| Qwen2.5-7B-Instruct (N1) | NVIDIA L4, A10G and L40S (AWS), 3 test sets | 45, 53, 57 | identical |
| Qwen2.5-1.5B and 7B-Instruct (N1) | Google Cloud TPU v6e and v5e | 881, 107, 155 | identical to the pinned digests; per-position logs in [samples/](samples/n1-chips-2026-12) and verdicts in [evidence/google-tpu-v5e-2026-12-15](evidence/google-tpu-v5e-2026-12-15), [evidence/google-tpu-v6e-2026-12-15](evidence/google-tpu-v6e-2026-12-15) |

These are bit-exactness
results only; no speed is claimed.

## 4. Verifiable ZK Proofs Across All 12 Peaks (v4.0.0, measured 2027-01-01 to 2027-01-02)

All proofs below were generated on unmodified stock model weights and verified offline with the unified zero-GPU WebAssembly verifier (`zk-poe-wasm-v2/idemcore_zk_poe_m5_wasm.wasm`) and machine-checked Lean 4 specification (**132 theorems**, `0 sorry`):

| Peak | Protocol / Wire Format | Stock Model | Cross-Silicon Parity | WASM Tamper Rejections | Lean 4 | DOI / Standard |
|---|---|---|---|---|---|---|
| Peak #7 v2 | ZK-Compliance 28/28L (`IDEMZUNC` v2 / `IDEMZUNP` v2) | `Qwen3-1.7B` (28/28L) | 4/4 0-bit `NVIDIA H100 == AMD Instinct MI300X` | 40/40 PASS | 22 (+4 PoT) | `10.5281/zenodo.25868158` / L2 `-01` |
| Peak #8 v2 | ZK-Multimodal 27/27 ViT + 48/48 MoE (`ZMUL` v3 / `ZMUP` v3) | `Qwen3-VL-30B-A3B` | 0-bit `NVIDIA H100 == AMD Instinct MI300X` | 30/30 PASS | 19 | `10.5281/zenodo.25869619` / L6 `-00` |
| Peak #10 v2 | ZK-KV-Cache O(1) 310/310 tensors (`IDEMZKV1` v2 / `IDEMZKVP` v2) | `Qwen3-1.7B` (310/310) | 12/12 0-bit `CPU == NVIDIA H100 == AMD Instinct MI300X` | 108/108 PASS | 20 (+12 Rec) | `10.5281/zenodo.25871214` / L4 `-03` |
| Peak #11 v4 | ZK-PrivateWeights Zero-Gap 310/310 (`ZPRW` v4 / `ZPRP` v4) | `Qwen3-1.7B` (310/310) | 4/4 0-bit `NVIDIA H100 == AMD Instinct MI300X` | 38/38 PASS | 27 | `10.5281/zenodo.25885847` / L4 `-03` |
| Peak #12 | ZK-Video+Control 4-frame + 6 safety gates (`ZMVC` v1 / `ZMVP` v1) | `Qwen3-VL-30B-A3B` | 4/4 0-bit `NVIDIA H100 == AMD Instinct MI300X` | 36/36 PASS | 7 | L6 `draft-wick-ai-multimodal-physical-proof-00` |
