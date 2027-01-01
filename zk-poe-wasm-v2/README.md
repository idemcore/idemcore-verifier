# idemcore-verifier v2.0.0 (Apache-2.0 — Standalone Zero-GPU WASM Verifier)

Standalone, zero-dependency WebAssembly (`wasm32-unknown-unknown`) verifier and verified Milestone M5.5 Turbo proof bundles for unmodified official stock **`Qwen/Qwen3-30B-A3B`** (Hugging Face revision `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, 48 layers, 30.5B total / 3.3B active parameters, zero weight modification).

Companion specification: Internet-Draft `draft-wick-ai-zk-execution-proof-00` (Layer 4 of the Idemcore verifiable AI trust stack).

## Contents (Strictly Verifier-Only)

- `idemcore_zk_poe_m5_wasm.wasm` — Standalone zero-import WASM verifier (`264,698 B` = `258.5 KiB`)
- `verify_m55_wasm.mjs` — Node.js CLI verification & tamper-rejection harness
- `index.html` — Standalone static Live Browser Verifier (zero backend, zero external CDN)
- `vectors/single_qwen3_stock_bundle.bin` — Stock 48-layer 30B single-token proof (`1,735,301 B`; **0-bit identical** on NVIDIA H100 and AMD MI300X)
- `vectors/single_qwen3_stock_policy.bin` — Caller-pinned `TrustedPolicy` (`IDEMPOL1`, `112 B`)
- `vectors/batched_qwen3_stock_bundle.bin` — Stock 48-layer 30B 8-step batched full-prefill+decode proof (`4,320,700 B`, 5 prompt tokens + 4 decode tokens, 0 unproved prefix)
- `vectors/batched_qwen3_stock_policy.bin` — Caller-pinned `TrustedPolicy` (`IDEMPOL1`, `124 B`)
- `SHA256SUMS` — SHA-256 digests for all staged files

## Verified SHA-256 Checksums

- `model_weight_root`: `6c47aac05e1e83d9413fd78b99eeb136f664bd47e868832177d83e76a693edd8`
- `single_qwen3_stock_bundle.bin`: `d67ad15fdfd4e321c6e307fcaa9b9023fcb3e86404e44328585f6ec21b56ee95`
- `batched_qwen3_stock_bundle.bin`: `cc2d41c274580594fe940a0a0c483de1fa8939a2e2bed046e23ff10d175b52df`
- `idemcore_zk_poe_m5_wasm.wasm`: `6ba313c2f0fa403ba2152352ed1f3efeefea78e6f703afb370a7fef0c8a83009`

## Quick Self-Verification (Zero GPU Required)

```bash
# 1. Verify file integrity
sha256sum -c SHA256SUMS

# 2. Verify single-token stock Qwen3-30B-A3B proof (H100 == MI300X 0-bit identical) + tamper tests
node verify_m55_wasm.mjs single vectors/single_qwen3_stock_bundle.bin vectors/single_qwen3_stock_policy.bin ./idemcore_zk_poe_m5_wasm.wasm 5

# 3. Verify 8-step batched full-prefill+decode stock Qwen3-30B-A3B proof + tamper tests
node verify_m55_wasm.mjs batched vectors/batched_qwen3_stock_bundle.bin vectors/batched_qwen3_stock_policy.bin ./idemcore_zk_poe_m5_wasm.wasm 5

# 4. Run Live Browser Verifier locally (no backend needed)
python3 -m http.server 8080
# Open http://localhost:8080/index.html in Chromium / Chrome / Firefox / Safari
```

## WASM Export ABI & Fail-Closed Return Codes

Exports: `memory`, `alloc(len)`, `dealloc(ptr, len)`, `verify_m55_single_pinned(proof_ptr, proof_len, policy_ptr, policy_len)`, `verify_m55_batched_pinned(proof_ptr, proof_len, policy_ptr, policy_len)`.

- `1` — **PASS** (caller-pinned `TrustedPolicy` matched AND cryptographic proof verified)
- `0` — **FAIL** (cryptographic verification failed)
- `-1` — **PARSE ERROR** (malformed or truncated envelope)
- `-2` — **POLICY VIOLATION** (`N12`: `model_weight_root`, architecture dimensions, tokens, `min_queries`, or `min_pow_bits` mismatch)

## Soundness & Scope Notes

- Cryptographic soundness: **101-bit conjectured** / **63.5-bit proven Johnson bound**.
- MoE active-expert routing indices and router weights are public proof metadata (verifiable execution integrity, not zero-knowledge hiding of routing).
- AMD MI300X proof vectors are strictly non-commercial R&D artifacts; commercial Idemcore workloads run exclusively on AWS EC2.
