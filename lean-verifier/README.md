# Idemcore Lean 4 Formal Verifier Specification (v5.1.0)

Machine-checked Lean 4 (`v4.15.0`) formal specifications of the Idemcore verifier invariants across all published layers and peaks.

## Modules (287 public theorems total, 0 `sorry`, 0 custom axioms)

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
| `IdemcoreVerifier/ZkDualBlind.lean` | 24 | Peak #13 ZK-DualBlind 310/310-tensor dual-blind inference invariants |
| `IdemcoreVerifier/ZkDistributed.lean` | 19 | Peak #14 ZK-Distributed multi-node sharded inference continuity invariants |
| `IdemcoreVerifier/ZkRlGrpo.lean` | 16 | Peak #15 ZK-RL-GRPO verifiable reinforcement learning step invariants |
| `IdemcoreVerifier/ZkDualBlindV2.lean` | 16 | Peak #16 ZK-DualBlind v2 streaming multi-token invariants |
| `IdemcoreVerifier/ZkFullBackwardV2.lean` | 20 | Peak #17 v2 Full-Model ZK Backward Pass 28/28L / 310/310-tensor invariants (RoPE, Cross-Entropy, tied-embedding, per-element optimizer, 28-layer wiring, blinding) |
| `IdemcoreVerifier/ZkKvStreaming.lean` | 22 | Peak #18 O(1) Streaming KV-Cache long-context invariants (4K/32K/128K constant frame size, paged capacity, eviction & continuity) |
| `IdemcoreVerifier/ZkFrontierDualBlind.lean` | 22 | Peak #19 Frontier 3-Shard Dual-Blind continuity, zero-weight-leak & zero-I/O-leak invariants |
| `IdemcoreVerifier/PqReceipt.lean` | 16 | Peak #20 Post-Quantum Hybrid (`Ed25519+ML-DSA-65`, FIPS 204/205) domain separation, downgrade prevention, length pinning & JCS validation invariants |
| **Total** | **287** | **All 19 modules build cleanly with 0 errors, 0 `sorry`, and strictly standard Lean 4 axioms** |

## Building

Requires `elan` / Lean 4 (`v4.15.0`):

```bash
cd lean-verifier
lake build
```
