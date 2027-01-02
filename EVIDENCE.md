# Evidence pack (format v2)

Every digest below is recomputed from the shipped logs by one command:

```sh
make verify            # or: python3 -m idemcore_verify samples
```

It reads [samples/HASHES.tsv](samples/HASHES.tsv) (the published `CHAIN`
values) and [samples/PAIRS.tsv](samples/PAIRS.tsv) (which log must match
which), recomputes every `CHAIN` from the position lines, re-compares every
pair, and prints `PASS` or `FAIL`. Standard library only.

## Re-issue status

Verifier 0.4.0 checks format v2 only. Published runs are re-issued as format
v2 logs of the same run (same model, same workload, same device class). A
re-issued log covers exactly the positions of the log it replaces.

### Available in format v2 now (x86-64 host)

| Model | Workload | Positions | CHAIN | File |
|---|---|---|---|---|
| Qwen2.5-0.5B (a) | W3260 | 3260 | `7fee20dbe7c0c8490add7a4392de187cc08fd303bbef914b6e1b98e9d8c3f065` | [x86_64.log](samples/qwen2.5-0.5b-a/x86_64.log), [second run](samples/qwen2.5-0.5b-a/x86_64_run2.log) |
| Qwen2.5-0.5B (a) | W240 | 240 | `224cc35af810655edb2071f2dea6e8575b2f6db81edfeb4851a7261328340027` | [x86_64_sub240.log](samples/qwen2.5-0.5b-a/x86_64_sub240.log), [second run](samples/qwen2.5-0.5b-a/x86_64_sub240_run2.log) |
| Qwen2.5-7B (a) | W512 | 512 | `18bc03ff693322bba5bd0f6969dc0291077aced5683602ff2604849fbdf55302` | [x86_64.log](samples/qwen2.5-7b-a/x86_64.log), [second run](samples/qwen2.5-7b-a/x86_64_run2.log) |
| Qwen2.5-7B (a) | W512, first 64 | 64 | `a606b312752c6c3bfbd21e96513abe36fc09bdda671d4d82fdc396125a620b98` | [x86_64_first64.log](samples/qwen2.5-7b-a/x86_64_first64.log) |
| Qwen2.5-7B (b) | W512 | 512 | `cf10ae9c81731610ad975c49852cbaa82ad61fdf94fd9cf3b1180700bef8c22d` | [x86_64.log](samples/qwen2.5-7b-b/x86_64.log), [second run](samples/qwen2.5-7b-b/x86_64_run2.log) |
| Qwen2.5-7B (b) | W512, first 128 (W128) | 128 | `9320ecc5db7a3661f179672c7c156c9e1267afc997a873916b7fed293f747d01` | [x86_64_first128.log](samples/qwen2.5-7b-b/x86_64_first128.log) |
| Qwen2.5-7B (c) | W64 | 64 | `084adba34ef1f010593ec5e107f5ecdcd33c14e66fed324b1fc441d1a86c4a5e` | [x86_64.log](samples/qwen2.5-7b-c/x86_64.log) |

Each "second run" is an independent run and
has the same `CHAIN`. The first-64 and first-128 logs match the W512 logs
line by line (`compare --subset`).

A device whose log is re-issued for one of these workloads must give the
`CHAIN` shown here (for the same positions in the same order).

### Device and phone logs in format v2

Every NVIDIA log and the Galaxy Z Fold5 logs published earlier have
been re-run and re-issued in format v2: 111 logs (37 single-sequence logs,
69 multi-sequence logs and 5 Galaxy Z Fold5 logs). Each one's `CHAIN` (and the
`STREAMS` digest of multi-sequence logs) is in [samples/HASHES.tsv](samples/HASHES.tsv);
[samples/PAIRS.tsv](samples/PAIRS.tsv) lists the pairs that must match (the current counts are in the README).
For each re-run, the earlier-format chain digest of the same run equals
the previously published one.

| Family | Devices | Logs | `CHAIN` (index 0 for multi-sequence logs) |
|---|---|---|---|
| Qwen2.5-0.5B (a), W3260 | NVIDIA T4; Galaxy Z Fold5 | 2 | `7fee20db…f065` (same as x86-64 host) |
| Qwen2.5-0.5B (a), W240 | Galaxy Z Fold5 | 1 | `224cc35a…0027` (same as x86-64 host) |
| Qwen2.5-7B (a), W512 | NVIDIA A10 | 1 | `18bc03ff…5302` (same as x86-64 host) |
| Qwen2.5-7B (b), W512 | NVIDIA A10 | 1 | `cf10ae9c…c22d` (same as x86-64 host) |
| Qwen2.5-7B (b), first 128 | Galaxy Z Fold5, 3 runs | 3 | `9320ecc5…7d01` (same as x86-64 host) |
| Qwen2.5-7B (b), multi-sequence | NVIDIA A10G, A10 | 40 | every row matches the x86-64 host log |
| Qwen2.5-7B (c), W64 | NVIDIA H100, H200, A100, B200, L4, RTX PRO 6000, GeForce RTX 3090, RTX 4090, RTX 5090 | 9 | `084adba3…4a5e` (same as x86-64 host) |
| Qwen2.5-7B (c), multi-sequence | NVIDIA H100, H200, A100, B200, L4, RTX PRO 6000, GeForce RTX 4090, RTX 5090 | 29 | every row matches the x86-64 host log |
| Qwen2.5-7B (d), 256 generations | NVIDIA A10, L40S, A100, H100, H200, RTX PRO 6000, L4, B200 | 8 | one `CHAIN` for all eight |
| Idemcore 27B, 3 test sets | NVIDIA A100, H200, GeForce RTX 3090, RTX 5090 | 12 | one `CHAIN` per test set, equal on all four devices |
| Idemcore 35B (MoE), 3 test sets | NVIDIA A100 and AMD Instinct MI350X (measured 2026-11-22) | 6 | published; MI350X matches A100 |
| gpt-oss-20b (MoE), W512 | x86-64 host, NVIDIA L40S | 2 | published; same `CHAIN` on both |
| gpt-oss-120b (MoE), W512 | x86-64 host, NVIDIA H100 | 2 | published; same `CHAIN` on both |

The Snapdragon judge kit on <https://idemcore.net/verify/snapdragon> carries
the format v2 logs of the 0.5B and 7B Snapdragon runs (Galaxy Z Fold5) and of the 0.5B run on NVIDIA A100, H100, L4 and RTX PRO 6000.

### Re-issued 2026-11-21

| Run | Logs | Status |
|---|---|---|
| gpt-oss-20b (MoE) W512, x86-64 host | [x86_64.log](samples/gpt-oss-20b/x86_64.log) | published; same `CHAIN` as NVIDIA L40S |
| gpt-oss-120b (MoE) W512, x86-64 host | [x86_64.log](samples/gpt-oss-120b/x86_64.log) | published; same `CHAIN` as NVIDIA H100, all 512 positions |
| Qwen2.5-0.5B (a), Galaxy Z Fold5 (second device run), W240 and W3260 | listed in [samples/HASHES.tsv](samples/HASHES.tsv) | published; same `CHAIN` as x86-64 host (`7fee20db…f065`, `224cc35a…0027`) |
| Qwen2.5-0.5B (a), AMD Instinct MI350X, W3260 | [W3260](samples/qwen2.5-0.5b-a/amd_mi350x.log) | published; measured 2026-11-22; same `CHAIN` as x86-64 host (`7fee20db…f065`) |
| Qwen2.5-7B (b), AMD Instinct MI350X, W512 and multi-sequence W128 | [W512](samples/qwen2.5-7b-b/amd_mi350x.log), [multi-sequence](samples/multi-sequence/qwen2.5-7b-b/amd_mi350x/) | published; measured 2026-11-22; same `CHAIN` as x86-64 / A10 (`cf10ae9c…c22d` W512; `9320ecc5…7d01` W128) |
| Qwen2.5-7B (c), AMD Instinct MI350X, W64 and multi-sequence | [W64](samples/qwen2.5-7b-c/amd_mi350x.log), [multi-sequence](samples/multi-sequence/qwen2.5-7b-c/amd_mi350x/) | published; measured 2026-11-22; same `CHAIN` as H100 (`084adba3…4a5e`) |
| Idemcore 27B, AMD Instinct MI350X, 3 test sets | [short](samples/idemcore-27b/amd_mi350x_short.log), [eval](samples/idemcore-27b/amd_mi350x_eval.log), [dec](samples/idemcore-27b/amd_mi350x_dec.log) | published; measured 2026-11-22; matches A100, H200, 3090 and 5090 |
| Qwen3.8-27B (N1 v1.0 engine, measured 2026-12-04), n1-27b-424 | [H100](samples/n1-v1.0-qwen3.8-27b/nvidia_h100.log), [H200](samples/n1-v1.0-qwen3.8-27b/nvidia_h200.log), [A100](samples/n1-v1.0-qwen3.8-27b/nvidia_a100.log), [RTX PRO 6000](samples/n1-v1.0-qwen3.8-27b/nvidia_rtx_pro_6000.log), [RTX 5090](samples/n1-v1.0-qwen3.8-27b/nvidia_rtx_5090.log), [B200](samples/n1-v1.0-qwen3.8-27b/nvidia_b200.log), [L40S](samples/n1-v1.0-qwen3.8-27b/nvidia_l40s.log) | published; one `CHAIN` (`17fd53ca…3c8`) for all seven devices; six pairs against the H100 log |
| Idemcore 35B (MoE), AMD Instinct MI350X, 3 test sets | [short](samples/idemcore-35b-moe/amd_mi350x_short.log), [eval](samples/idemcore-35b-moe/amd_mi350x_eval.log), [dec](samples/idemcore-35b-moe/amd_mi350x_dec.log) | published; measured 2026-11-22; matches A100 |
| Qwen2.5-7B (a), Galaxy Z Fold5, first 64 | [android_fold5_first64.log](samples/qwen2.5-7b-a/android_fold5_first64.log) | published |
| Windows 11 ARM64 laptop (Snapdragon X Plus): 0.5B W240 and W3260, 7B (b) first 128 | listed in [samples/HASHES.tsv](samples/HASHES.tsv) | published; written by the fixed logger with LF line endings. The earlier files with Windows line endings fail the check and are not published or edited |

### Not yet re-issued

| Run | Status |
|---|---|
| x86-64 host repeat runs of Qwen2.5-7B (b) (six runs) | replaced by the independent second run above |

Qwen2.5-7B (b)4) is withdrawn from the published evidence: its model
file is no longer available, so it cannot be re-issued in format v2.
Until a run is re-issued, its result stays documented in
[RESULTS.md](RESULTS.md) but cannot be checked with this verifier.

### Added in v4.0.0 (2027-01-02) — Unified All-12-Peaks WASM Verifier, Lean 4 (132 Theorems) & Release Vectors

| Artifact | Location | Verification Status |
|---|---|---|
| Unified standalone WASM verifier (`825,137 B`) | `zk-poe-wasm-v2/idemcore_zk_poe_m5_wasm.wasm` | SHA-256 `6edae6294402c588b605bb4de83bcdc24111c1117198fc818236bd8f6e6a3006`, 14 verification modes PASS |
| Lean 4 formal specification (11 modules, 132 theorems) | `lean-verifier/IdemcoreVerifier/*.lean` | `lake build` PASS, 0 `sorry`, 0 custom axioms |
| Layer-5 ZK-Agent 4-step trajectory (`1,071,621 B`) + policy (`272 B`) | `zk-poe-wasm-v2/vectors-v3/banking_4step.zagt` | WASM PASS + tamper REJECT |
| Peak #6 Recursive IVC O(1) (`83,754 B`) + policy (`154 B`) | `zk-poe-wasm-v2/vectors-v4/ivc_n1024_128bit_zrec.bin` | WASM PASS + tamper REJECT |
| Peak #11 v4 Zero-Gap 310/310 receipts (`27,436,047 B` & `35,548,051 B`) + `160 B` policies | GitHub Release `v4.0.0` assets (`zprw_v4_101bit.bin`, `zprw_v4_128bit.bin`) & `vectors-v4/zprp_v4_*.bin` | 0-bit `NVIDIA H100 == AMD Instinct MI300X`, WASM PASS + tamper REJECT |
