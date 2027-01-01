/-!
  Idemcore ZK-PoE v2 Formal Verifier Specification — Core Types.
  Mirrors `prototype/m5_5/src/codec.rs`, `src/soundness.rs`, and `wasm-verifier/src/lib.rs`.
-/
namespace IdemcoreVerifier

/-- 32-byte cryptographic digest (SHA-256 or BLAKE3-256). -/
abbrev Hash256 := List UInt8

/-- Model layer architectural parameters pinned by the caller. -/
structure LayerConfig where
  dModel     : Nat
  dQ         : Nat
  dKv        : Nat
  dFf        : Nat
  numExperts : Nat
  topK       : Nat
  deriving DecidableEq, Repr

/-- Caller-pinned `TrustedPolicy` (mirrors `codec.rs::TrustedPolicy`). -/
structure TrustedPolicy where
  expectedModelWeightRoot  : Hash256
  expectedNumLayers        : Nat
  expectedCfg              : LayerConfig
  expectedVocabSize        : Nat
  minQueries               : Nat
  minPowBits               : Nat
  expectedPromptTokenIds   : List Nat
  expectedGeneratedTokenIds : List Nat
  deriving DecidableEq, Repr

/-- Per-step KV-cache and layer state transition statement in a batched prefill+decode proof. -/
structure BatchedStepStatement where
  kvPos             : Nat
  inputTokenId      : Nat
  isDecode          : Bool
  kvCacheRootsIn    : List Hash256
  kvCacheRootsOut   : List Hash256
  outputTokenId     : Option Nat
  deriving DecidableEq, Repr

/-- Public proof statement carried inside a proof bundle. -/
structure ProofStatement where
  receiptSha256     : Hash256
  modelWeightRoot   : Hash256
  promptSha256      : Hash256
  promptTokenIds    : List Nat
  generatedTokenIds : List Nat
  numLayers         : Nat
  vocabSize         : Nat
  stepStmts         : List BatchedStepStatement
  deriving DecidableEq, Repr

/-- Private MoE routing commitment envelope (v2): carries ONLY hiding commitments,
    never raw expert indices, raw router logits, or raw router weights. -/
structure PrivateRoutingEnvelope where
  layerIndex            : Nat
  numExperts            : Nat
  topK                  : Nat
  expertTreeRoot        : Hash256
  routerLogitsCommit    : Hash256
  routingMaskCommit     : Hash256
  selectedExpertsCommit : Hash256
  openingBindingTag     : Hash256
  deriving DecidableEq, Repr

/-- Deserialized proof bundle envelope verified against a caller-pinned `TrustedPolicy`. -/
structure ProofEnvelope where
  cfg            : LayerConfig
  stmt           : ProofStatement
  numQueries     : Nat
  powBits        : Nat
  blowupLog2     : Nat  -- 3 for B = 8 (rate rho = 1/8)
  routing        : List PrivateRoutingEnvelope
  /-- Abstract cryptographic verification oracle representing RS-BaseFold + Sumcheck + LogUp + PoW checks. -/
  cryptoValid    : Bool
  deriving DecidableEq, Repr

/-- Return codes matching `wasm-verifier/src/lib.rs`:
    Valid = 1, InvalidProof = 0, ParseError = -1, PolicyMismatch = -2. -/
inductive VerifyResult where
  | Valid
  | InvalidProof
  | ParseError
  | PolicyMismatch
  deriving DecidableEq, Repr

end IdemcoreVerifier
