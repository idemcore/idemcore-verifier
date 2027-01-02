# Idemcore Verifier — Lean 4 Formal Specification (v4.0.0)

Zero-dependency Lean 4 specification (`leanprover/lean4:v4.15.0`, core `Init` only) formalizing the caller-pinned verifier envelopes and tamper-rejection invariants across all Idemcore proof layers (Layer 2 ZK-PoT / ZK-Compliance, Layer 4 ZK-PoE / ZK-Recursive / ZK-KV-Cache O(1) / ZK-PrivateWeights, Layer 5 ZK-Agent, and Layer 6 ZK-Multimodal / ZK-Video+Control).

## Modules (132 theorems total, 0 sorry, 0 custom axioms)

| Module | Theorems | Scope |
|---|---:|---|
| `IdemcoreVerifier/Types.lean` | 0 | Shared hash, policy, and envelope data types |
| `IdemcoreVerifier/Policy.lean` | 0 | Caller-pinned policy checks and soundness profile predicates |
| `IdemcoreVerifier/Invariants.lean` | 13 | Layer-4 ZK-PoE v1/v2/v3 policy pinning, 101-bit & 128-bit Johnson soundness, KV chain continuity |
| `IdemcoreVerifier/ZkAgent.lean` | 8 | Layer-5 ZK-Agent (`ZAGT` v1 / `ZAGP` v1) trajectory & policy invariants |
| `IdemcoreVerifier/ZkPot.lean` | 4 | Layer-2 ZK-PoT (`IDEMZPOT` / `IDEMZPOP`) training step & dataset binding invariants |
| `IdemcoreVerifier/ZkCompliance.lean` | 22 | Peak #7 v2 ZK-Compliance 28/28-layer (`IDEMZUNC` v2 / `IDEMZUNP` v2) non-membership & GDPR unlearning |
| `IdemcoreVerifier/ZkRecursive.lean` | 12 | Peak #6 Recursive IVC O(1) (`IDEMZREC` / `IDEMZREP`) folding & soundness invariants |
| `IdemcoreVerifier/ZkKvCacheO1.lean` | 20 | Peak #10 v2 ZK-KV-Cache O(1) 310/310-tensor (`IDEMZKV1` v2 / `IDEMZKVP` v2) constant-size proof invariants |
| `IdemcoreVerifier/ZkMultimodal.lean` | 19 | Peak #8 v2 ZK-Multimodal 27/27 ViT + 48/48 MoE (`ZMUL` v3 / `ZMUP` v3) chain & safety invariants |
| `IdemcoreVerifier/ZkPrivateWeights.lean` | 27 | Peak #11 v4 ZK-PrivateWeights Zero-Gap 310/310-tensor (`ZPRW` v4 / `ZPRP` v4) zero-weight-leak invariants |
| `IdemcoreVerifier/ZkVideoControl.lean` | 7 | Peak #12 ZK-Video+Control (`ZMVC` v1 / `ZMVP` v1) 4-frame temporal & 6-gate control safety invariants |
| **Total** | **132** | **All 11 modules build cleanly with 0 errors and 0 `sorry`** |

## Building

Requires `elan` / Lean 4 (`v4.15.0`):

```bash
cd lean-verifier
lake build
```
