import IdemcoreVerifier.Types
import IdemcoreVerifier.Policy

/-!
  Idemcore ZK-PoT (Zero-Knowledge Proof-of-Training, ZPOT v1 / ZPOP v1) Formal Verifier Specification.
  Mirrors `prototype/m5_5/src/zk_pot.rs` and `wasm-verifier/src/lib.rs::verify_zk_pot_training`.

  Proves (with 0 `sorry` and 0 custom axioms):
  1. Dataset provenance invariant: every training step's mini-batch sample belongs to `expectedDatasetRoot`.
  2. Weight & optimizer hash-chain continuity: `initialWeightRoot -> finalWeightRoot` and
     `initialOptStateRoot -> finalOptStateRoot` with contiguous step indices `0 .. T-1` and no
     skipped, reordered, or backdoor-injected steps.
  3. Soundness floor enforcement: `101-bit` (`Q >= 50, pow >= 26`) and `128-bit` (`Q >= 68, pow >= 26`)
     proven Johnson soundness at blowup `B = 8`, plus `baseModelRoot` and `hyperparamRoot` pinning.
-/

namespace IdemcoreVerifier

/-- Caller-pinned `ZkPotTrustedPolicy` (`ZPOP` v1). -/
structure ZkPotTrustedPolicy where
  expectedBaseModelRoot      : Hash256
  expectedDatasetRoot        : Hash256
  expectedHyperparamRoot     : Hash256
  expectedInitialWeightRoot  : Hash256
  expectedFinalWeightRoot    : Hash256
  expectedInitialOptRoot     : Hash256
  expectedFinalOptRoot       : Hash256
  expectedNumSteps           : Nat
  minQueries                 : Nat
  minPowBits                 : Nat
  deriving DecidableEq, Repr

/-- Per-step training statement inside a `ZPOT` v1 bundle. -/
structure ZkPotStep where
  stepIndex          : Nat
  datasetMemberValid : Bool
  prevWeightRoot     : Hash256
  nextWeightRoot     : Hash256
  prevOptRoot        : Hash256
  nextOptRoot        : Hash256
  sumcheckAndAlgOk   : Bool
  deriving DecidableEq, Repr

/-- Deserialized `ZPOT` v1 training proof envelope. -/
structure ZkPotEnvelope where
  baseModelRoot     : Hash256
  datasetRoot       : Hash256
  hyperparamRoot    : Hash256
  initialWeightRoot : Hash256
  finalWeightRoot   : Hash256
  initialOptRoot    : Hash256
  finalOptRoot      : Hash256
  numQueries        : Nat
  powBits           : Nat
  steps             : List ZkPotStep
  pcsValid          : Bool
  deriving DecidableEq, Repr

/-- Policy check for `ZPOT` v1 (mirrors `verify_zk_pot_bundle` policy checks). -/
def checkZkPotPolicy (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope) : Bool :=
  decide (env.baseModelRoot = pol.expectedBaseModelRoot) &&
  decide (env.datasetRoot = pol.expectedDatasetRoot) &&
  decide (env.hyperparamRoot = pol.expectedHyperparamRoot) &&
  decide (env.initialWeightRoot = pol.expectedInitialWeightRoot) &&
  decide (env.finalWeightRoot = pol.expectedFinalWeightRoot) &&
  decide (env.initialOptRoot = pol.expectedInitialOptRoot) &&
  decide (env.finalOptRoot = pol.expectedFinalOptRoot) &&
  decide (env.steps.length = pol.expectedNumSteps) &&
  decide (env.steps.length > 0) &&
  decide (env.numQueries >= pol.minQueries) &&
  decide (env.powBits >= pol.minPowBits) &&
  decide (johnsonSoundnessBitsX2 env.numQueries env.powBits >= 200)

/-- Recursive step-chain verification: checks contiguous `stepIndex`, dataset Merkle membership,
    weight/optimizer hash-chain continuity, and sumcheck/algebraic step validity. -/
def checkZkPotSteps (idx : Nat) (curW curOpt : Hash256) (finalW finalOpt : Hash256) :
    List ZkPotStep → Bool
  | [] => decide (curW = finalW) && decide (curOpt = finalOpt)
  | s :: rest =>
      decide (s.stepIndex = idx) &&
      s.datasetMemberValid &&
      decide (s.prevWeightRoot = curW) &&
      decide (s.prevOptRoot = curOpt) &&
      s.sumcheckAndAlgOk &&
      checkZkPotSteps (idx + 1) s.nextWeightRoot s.nextOptRoot finalW finalOpt rest

/-- Full caller-pinned `ZPOT` v1 verifier (mirrors `verify_zk_pot_bundle_pinned`). -/
def verifyZkPotPinned (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope) : VerifyResult :=
  if !checkZkPotPolicy pol env then
    VerifyResult.PolicyMismatch
  else if !checkZkPotSteps 0 env.initialWeightRoot env.initialOptRoot env.finalWeightRoot env.finalOptRoot env.steps then
    VerifyResult.InvalidProof
  else if !env.pcsValid then
    VerifyResult.InvalidProof
  else
    VerifyResult.Valid

/-- Standard 101-bit proven Johnson policy floor for `ZPOT` v1 (`Q >= 50, pow >= 26`). -/
def isZkPot101BitPolicy (pol : ZkPotTrustedPolicy) : Prop :=
  pol.minQueries >= 50 ∧ pol.minPowBits >= 26

/-- Opt-in 128-bit proven Johnson policy floor for `ZPOT` v1 (`Q >= 68, pow >= 26`). -/
def isZkPot128BitPolicy (pol : ZkPotTrustedPolicy) : Prop :=
  pol.minQueries >= 68 ∧ pol.minPowBits >= 26

private theorem verifyZkPotPinned_valid_parts
    (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope)
    (hValid : verifyZkPotPinned pol env = VerifyResult.Valid) :
    checkZkPotPolicy pol env = true ∧
    checkZkPotSteps 0 env.initialWeightRoot env.initialOptRoot env.finalWeightRoot env.finalOptRoot env.steps = true ∧
    env.pcsValid = true := by
  unfold verifyZkPotPinned at hValid
  cases hPol : checkZkPotPolicy pol env <;> simp [hPol] at hValid
  cases hSteps : checkZkPotSteps 0 env.initialWeightRoot env.initialOptRoot env.finalWeightRoot env.finalOptRoot env.steps <;> simp [hSteps] at hValid
  cases hPcs : env.pcsValid <;> simp [hPcs] at hValid
  exact ⟨rfl, rfl, rfl⟩

private theorem checkZkPotSteps_all_valid
    (idx : Nat) (curW curOpt finalW finalOpt : Hash256) (steps : List ZkPotStep)
    (h : checkZkPotSteps idx curW curOpt finalW finalOpt steps = true) :
    ∀ s ∈ steps, s.datasetMemberValid = true ∧ s.sumcheckAndAlgOk = true := by
  induction steps generalizing idx curW curOpt with
  | nil =>
      intro s hs
      cases hs
  | cons hd tl ih =>
      unfold checkZkPotSteps at h
      simp only [Bool.and_eq_true, decide_eq_true_eq] at h
      rcases h with ⟨⟨⟨⟨⟨_, hDs⟩, _⟩, _⟩, hAlg⟩, hRest⟩
      intro s hs
      cases hs with
      | head => exact ⟨hDs, hAlg⟩
      | tail _ hMem => exact ih (idx + 1) hd.nextWeightRoot hd.nextOptRoot hRest s hMem

private theorem checkZkPotSteps_head_anchor
    (idx : Nat) (curW curOpt finalW finalOpt : Hash256) (hd : ZkPotStep) (tl : List ZkPotStep)
    (h : checkZkPotSteps idx curW curOpt finalW finalOpt (hd :: tl) = true) :
    hd.stepIndex = idx ∧ hd.prevWeightRoot = curW ∧ hd.prevOptRoot = curOpt := by
  unfold checkZkPotSteps at h
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  exact ⟨h.1.1.1.1.1, h.1.1.1.2, h.1.1.2⟩

private theorem checkZkPotSteps_last_anchor
    (idx : Nat) (curW curOpt finalW finalOpt : Hash256) (steps : List ZkPotStep)
    (hNonEmpty : steps ≠ [])
    (h : checkZkPotSteps idx curW curOpt finalW finalOpt steps = true) :
    (steps.getLast hNonEmpty).nextWeightRoot = finalW ∧
    (steps.getLast hNonEmpty).nextOptRoot = finalOpt := by
  induction steps generalizing idx curW curOpt with
  | nil => contradiction
  | cons hd tl ih =>
      unfold checkZkPotSteps at h
      simp only [Bool.and_eq_true, decide_eq_true_eq] at h
      cases tl with
      | nil =>
          unfold checkZkPotSteps at h
          simp only [Bool.and_eq_true, decide_eq_true_eq] at h
          exact h.2
      | cons hd2 tl2 =>
          have hNe : hd2 :: tl2 ≠ [] := List.cons_ne_nil _ _
          have hRec := ih (idx + 1) hd.nextWeightRoot hd.nextOptRoot hNe h.2
          simpa using hRec

/-- **Theorem ZPOT-1 (Dataset Provenance & Zero-Poisoning Invariant):**
    Any accepted `ZPOT` v1 proof MUST match `pol.expectedDatasetRoot` AND every single training
    step's mini-batch sample MUST have a valid SHA-256 Merkle membership proof under that root. -/
theorem zkpot_dataset_provenance_invariant
    (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope)
    (hValid : verifyZkPotPinned pol env = VerifyResult.Valid) :
    env.datasetRoot = pol.expectedDatasetRoot ∧
    ∀ s ∈ env.steps, s.datasetMemberValid = true := by
  have ⟨hPol, hSteps, _⟩ := verifyZkPotPinned_valid_parts pol env hValid
  unfold checkZkPotPolicy at hPol
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hPol
  have hAll := checkZkPotSteps_all_valid 0 env.initialWeightRoot env.initialOptRoot
    env.finalWeightRoot env.finalOptRoot env.steps hSteps
  exact ⟨hPol.1.1.1.1.1.1.1.1.1.1.2, fun s hs => (hAll s hs).1⟩

/-- **Theorem ZPOT-2 (Weight & Optimizer Hash-Chain Continuity — Anti-Backdoor & Anti-Skip):**
    Any accepted `ZPOT` v1 proof is non-empty, starts at `expectedInitialWeightRoot` and
    `expectedInitialOptRoot`, ends at `expectedFinalWeightRoot` and `expectedFinalOptRoot`,
    has every step's sumcheck + backward + optimizer algebraic constraints valid, and binds
    `expectedBaseModelRoot` and `expectedHyperparamRoot`. -/
theorem zkpot_weight_and_opt_chain_continuity
    (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope)
    (hValid : verifyZkPotPinned pol env = VerifyResult.Valid) :
    ∃ (hNe : env.steps ≠ []),
      env.baseModelRoot = pol.expectedBaseModelRoot ∧
      env.hyperparamRoot = pol.expectedHyperparamRoot ∧
      (env.steps.head hNe).stepIndex = 0 ∧
      (env.steps.head hNe).prevWeightRoot = pol.expectedInitialWeightRoot ∧
      (env.steps.head hNe).prevOptRoot = pol.expectedInitialOptRoot ∧
      (env.steps.getLast hNe).nextWeightRoot = pol.expectedFinalWeightRoot ∧
      (env.steps.getLast hNe).nextOptRoot = pol.expectedFinalOptRoot ∧
      (∀ s ∈ env.steps, s.sumcheckAndAlgOk = true) := by
  have ⟨hPol, hSteps, _⟩ := verifyZkPotPinned_valid_parts pol env hValid
  unfold checkZkPotPolicy at hPol
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hPol
  have hBase : env.baseModelRoot = pol.expectedBaseModelRoot := hPol.1.1.1.1.1.1.1.1.1.1.1
  have hHp : env.hyperparamRoot = pol.expectedHyperparamRoot := hPol.1.1.1.1.1.1.1.1.1.2
  have hInitW : env.initialWeightRoot = pol.expectedInitialWeightRoot := hPol.1.1.1.1.1.1.1.1.2
  have hFinalW : env.finalWeightRoot = pol.expectedFinalWeightRoot := hPol.1.1.1.1.1.1.1.2
  have hInitO : env.initialOptRoot = pol.expectedInitialOptRoot := hPol.1.1.1.1.1.1.2
  have hFinalO : env.finalOptRoot = pol.expectedFinalOptRoot := hPol.1.1.1.1.1.2
  have hLenPos : env.steps.length > 0 := hPol.1.1.1.2
  have hNe : env.steps ≠ [] := List.ne_nil_of_length_pos hLenPos
  cases hList : env.steps with
  | nil => exact absurd hList hNe
  | cons hd tl =>
      rw [hList] at hSteps
      have ⟨hIdx0, hW0, hO0⟩ := checkZkPotSteps_head_anchor 0 env.initialWeightRoot env.initialOptRoot
        env.finalWeightRoot env.finalOptRoot hd tl hSteps
      have hNe' : hd :: tl ≠ [] := List.cons_ne_nil _ _
      have ⟨hWLast, hOLast⟩ := checkZkPotSteps_last_anchor 0 env.initialWeightRoot env.initialOptRoot
        env.finalWeightRoot env.finalOptRoot (hd :: tl) hNe' hSteps
      have hAll := checkZkPotSteps_all_valid 0 env.initialWeightRoot env.initialOptRoot
        env.finalWeightRoot env.finalOptRoot (hd :: tl) hSteps
      refine ⟨hNe', hBase, hHp, ?_, ?_, ?_, ?_, ?_, ?_⟩
      · simpa [hList] using hIdx0
      · simpa [hList, hInitW] using hW0
      · simpa [hList, hInitO] using hO0
      · simpa [hList, hFinalW] using hWLast
      · simpa [hList, hFinalO] using hOLast
      · intro s hs
        exact (hAll s hs).2

/-- **Theorem ZPOT-3 (101-bit Proven Johnson Soundness for `ZPOT` v1):**
    Under a `101-bit` policy (`minQueries >= 50, minPowBits >= 26`), any accepted `ZPOT` v1 proof
    achieves `>= 101.0` proven Johnson bits (`3*Q + 2*pow >= 202`) and `>= 176` conjectured RS bits. -/
theorem zkpot_101bit_johnson_soundness
    (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope)
    (h101 : isZkPot101BitPolicy pol)
    (hValid : verifyZkPotPinned pol env = VerifyResult.Valid) :
    johnsonSoundnessBitsX2 env.numQueries env.powBits >= 202 ∧
    conjecturedSoundnessBits env.numQueries env.powBits >= 176 := by
  have ⟨hPol, _, _⟩ := verifyZkPotPinned_valid_parts pol env hValid
  unfold checkZkPotPolicy at hPol
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hPol
  have hQ : env.numQueries >= pol.minQueries := hPol.1.1.2
  have hPow : env.powBits >= pol.minPowBits := hPol.1.2
  rcases h101 with ⟨hMinQ, hMinPow⟩
  unfold johnsonSoundnessBitsX2 conjecturedSoundnessBits
  constructor <;> omega

/-- **Theorem ZPOT-4 (128-bit Proven Johnson Soundness for `ZPOT` v1):**
    Under an opt-in `128-bit` policy (`minQueries >= 68, minPowBits >= 26`), any accepted `ZPOT` v1
    proof achieves `>= 128.0` proven Johnson bits (`3*Q + 2*pow >= 256`) and `>= 230` conjectured RS bits. -/
theorem zkpot_128bit_johnson_soundness
    (pol : ZkPotTrustedPolicy) (env : ZkPotEnvelope)
    (h128 : isZkPot128BitPolicy pol)
    (hValid : verifyZkPotPinned pol env = VerifyResult.Valid) :
    johnsonSoundnessBitsX2 env.numQueries env.powBits >= 256 ∧
    conjecturedSoundnessBits env.numQueries env.powBits >= 230 := by
  have ⟨hPol, _, _⟩ := verifyZkPotPinned_valid_parts pol env hValid
  unfold checkZkPotPolicy at hPol
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hPol
  have hQ : env.numQueries >= pol.minQueries := hPol.1.1.2
  have hPow : env.powBits >= pol.minPowBits := hPol.1.2
  rcases h128 with ⟨hMinQ, hMinPow⟩
  unfold johnsonSoundnessBitsX2 conjecturedSoundnessBits
  constructor <;> omega

end IdemcoreVerifier
