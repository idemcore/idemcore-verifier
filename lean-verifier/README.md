# Idemcore ZK-PoE v2 — Lean 4 Formal Verifier Specification

Zero-dependency Lean 4 specification (`leanprover/lean4:v4.15.0`, core `Init` only — no Mathlib required) formalizing the caller-pinned verifier envelope and tamper-rejection invariants `N1`–`N12` from `prototype/m5_5/src/codec.rs` and `wasm-verifier/src/lib.rs`.

## Modules
- `IdemcoreVerifier/Types.lean`: `Hash256`, `LayerConfig`, `TrustedPolicy`, `BatchedStepStatement`, `ProofStatement`, `PrivateRoutingEnvelope`, `ProofEnvelope`, `VerifyResult`.
- `IdemcoreVerifier/Policy.lean`: `checkPolicy`, `checkKvAdjacent`, `checkKvChain`, `verifyPinned`, `johnsonSoundnessBitsX2`, `isV2Soundness100BitPolicy`.
- `IdemcoreVerifier/Invariants.lean`: Machine-checked theorems (zero `sorry`):
  - `n3_n12a_model_root_pinning`
  - `n12b_no_soundness_downgrade`
  - `v2_johnson_100bit_soundness` (`>= 101.0` bits proven Johnson soundness under `v2_soundness_100bit`)
  - `n12cd_prompt_and_output_binding`
  - `arch_pinning`
  - `n11b_prefill_empty_kv_root`
  - `n11c_kv_chain_head_continuity`
  - `n1_n10_crypto_failure_rejected`
  - `policy_mismatch_returns_code`

## Building
Requires `elan` / Lean 4 (`v4.15.0`):
```bash
cd lean-verifier
lake build
```
*(Note: `elan`/`lean`/`lake` are not pre-installed on this build box; install via `curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh` to run `lake build`.)*
