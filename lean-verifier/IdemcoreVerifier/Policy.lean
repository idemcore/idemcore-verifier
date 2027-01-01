import IdemcoreVerifier.Types

/-!
  Idemcore ZK-PoE v2 Formal Verifier Specification — Policy & KV-Chain Checks.
  Mirrors `check_cfg_and_params`, `verify_single_bundle_pinned`, `verify_batched_bundle_pinned`,
  and KV-cache prefill/continuity checks in `batched_seq.rs`.
-/

namespace IdemcoreVerifier

/-- Mirrors `codec.rs::check_cfg_and_params` + prompt/output token binding (N12a–N12d). -/
def checkPolicy (pol : TrustedPolicy) (env : ProofEnvelope) : Bool :=
  decide (env.stmt.modelWeightRoot = pol.expectedModelWeightRoot) &&
  decide (env.stmt.numLayers = pol.expectedNumLayers) &&
  decide (env.cfg = pol.expectedCfg) &&
  decide (env.stmt.vocabSize = pol.expectedVocabSize) &&
  decide (env.numQueries >= pol.minQueries) &&
  decide (env.powBits >= pol.minPowBits) &&
  decide (env.stmt.promptTokenIds = pol.expectedPromptTokenIds) &&
  decide (env.stmt.generatedTokenIds = pol.expectedGeneratedTokenIds)

/-- Adjacent KV-cache chain continuity check across batched steps (N11c). -/
def checkKvAdjacent : List BatchedStepStatement -> Bool
  | [] => true
  | [_] => true
  | s1 :: s2 :: rest =>
      decide (s1.kvCacheRootsOut = s2.kvCacheRootsIn) &&
      decide (s2.kvPos = s1.kvPos + 1) &&
      checkKvAdjacent (s2 :: rest)

/-- Full prefill + decode KV-cache chain verification (N11b + N11c):
    step 0 MUST begin from the canonical empty KV cache root at `kvPos = 0`,
    and every subsequent step MUST chain `kvCacheRootsOut[i] = kvCacheRootsIn[i+1]`. -/
def checkKvChain (emptyKvRoots : List Hash256) (steps : List BatchedStepStatement) : Bool :=
  match steps with
  | [] => false
  | s0 :: _ =>
      decide (s0.kvPos = 0) &&
      decide (s0.kvCacheRootsIn = emptyKvRoots) &&
      checkKvAdjacent steps

/-- Caller-pinned bundle verification (mirrors `verify_batched_bundle_pinned`). -/
def verifyPinned (emptyKvRoots : List Hash256) (pol : TrustedPolicy) (env : ProofEnvelope) : VerifyResult :=
  if !checkPolicy pol env then
    VerifyResult.PolicyMismatch
  else if !checkKvChain emptyKvRoots env.stmt.stepStmts then
    VerifyResult.InvalidProof
  else if !env.cryptoValid then
    VerifyResult.InvalidProof
  else
    VerifyResult.Valid

/-- Twice the proven Johnson soundness bits at B = 8 (log2 B = 3):
    2 * (Q * 1.5 + pow) = 3 * Q + 2 * pow.
    Reaching >= 100.0 bits proven Johnson soundness is equivalent to `3 * Q + 2 * pow >= 200`. -/
def johnsonSoundnessBitsX2 (numQueries powBits : Nat) : Nat :=
  3 * numQueries + 2 * powBits

/-- Conjectured RS proximity-gap soundness bits at B = 8 (log2 B = 3): 3 * Q + pow. -/
def conjecturedSoundnessBits (numQueries powBits : Nat) : Nat :=
  3 * numQueries + powBits

/-- Standard v2 `>= 100-bit` proven Johnson policy floor (B = 8, Q >= 50, pow >= 26 -> 101.0-bit Johnson). -/
def isV2Soundness100BitPolicy (pol : TrustedPolicy) : Prop :=
  pol.minQueries >= 50 ∧ pol.minPowBits >= 26

/-- Opt-in ZK-PoE v3 `>= 128-bit` proven Johnson soundness policy at B = 8:
    `minQueries >= 68` and `minPowBits >= 26` => `3*Q + 2*pow >= 256` (`>= 128.0` proven Johnson bits,
    `>= 230` conjectured RS bits). -/
def isV3Soundness128BitPolicy (pol : TrustedPolicy) : Prop :=
  pol.minQueries >= 68 ∧ pol.minPowBits >= 26

end IdemcoreVerifier
