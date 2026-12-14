# Qwen3.8-27B (N1 v1.0), set n1-27b-qual512, AMD Instinct

Per-position logs (format v2, one SHA-256 digest pair per position, no timings, no host data) of the N1 v1.0 engine on:

| File | Chip | Software | Measured |
|---|---|---|---|
| amd_mi350x.log | AMD Instinct MI350X | ROCm 7.0.2 | 2026-12-03 |
| amd_mi300x.log | AMD Instinct MI300X | ROCm 7.0.2 | 2026-12-05 |

Both logs have 4096 position rows and the same CHAIN,
`2f8c394cceebba2f9112580e5756ed973c3e6a673f8b755faddd0842fe06e0f2`, which is the pinned reference digest for this set.
The 424-position set (`n1-27b-424`, CHAIN `17fd53ca...3c8`) is in [../n1-v1.0-qwen3.8-27b](../n1-v1.0-qwen3.8-27b): both AMD logs there equal the NVIDIA H100 log, position by position.

Check: `make verify` from the repository root, or
`idemcore-verify compare samples/n1-v1.0-qwen3.8-27b-qual512/amd_mi350x.log samples/n1-v1.0-qwen3.8-27b-qual512/amd_mi300x.log`.

Bit-identical to the pinned reference. No speed is claimed. Product names are trademarks of their owners; this repository is not affiliated with them.
