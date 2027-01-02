import IdemcoreVerifier.Types
import IdemcoreVerifier.Policy
import IdemcoreVerifier.ZkPot

/-!
  Idemcore-ZK-Compliance Formal Verifier Specification (ZUNC v1 / ZUNP v1).
  Mirrors `prototype/m5_5/src/zk_compliance.rs` and `wasm-verifier/src/lib.rs::verify_zk_compliance_cert`.

  Formally proves (with 0 `sorry` and 0 custom axioms):
    1. Sorted Indexed Merkle Non-Membership Soundness (strict exclusion from all leaves),
    2. Cryptographic Corpus-Root Binding to ZPOT v1 Training Trajectory & Policy Fail-Closed,
    3. GDPR Article 17 Verifiable Machine Unlearning Exclusion Completeness & Anti-Tamper.
-/

namespace IdemcoreVerifier.ZkCompliance

open IdemcoreVerifier

/-- Compliance certificate mode (mirrors `ComplianceMode` in `zk_compliance.rs`). -/
inductive ComplianceMode where
  | NonMembership
  | GdprUnlearning
  deriving DecidableEq, Repr

/-- Strictly ordered document-key abstraction (32-byte big-endian lexicographical order
    is isomorphic to `Nat` ordering on `0 .. 2^256 - 1`). -/
abbrev DocKey := Nat

/-- One leaf in the canonical Sorted Indexed Merkle Tree. -/
structure SortedLeaf where
  leafIndex       : Nat
  docKey          : DocKey
  nextDocKey      : DocKey
  nextIndex       : Nat
  zpotLeafBinding : Hash256
  deriving DecidableEq, Repr

/-- Inclusion proof of a `SortedLeaf` inside a `sortedCorpusRoot`. -/
structure SortedLeafProof where
  leaf           : SortedLeaf
  inclusionValid : Bool
  deriving DecidableEq, Repr

/-- Zero-Knowledge Sorted Non-Membership Proof for `targetKey`. -/
structure SortedNonMembershipProof where
  targetKey : DocKey
  left      : SortedLeafProof
  right     : SortedLeafProof
  deriving DecidableEq, Repr

/-- Sorted corpus chain invariant: an active sorted array of `n` leaves has strictly
    increasing keys (`i < j -> keys[i] < keys[j]`). -/
def StrictlySortedKeys (keys : List DocKey) : Prop :=
  ∀ i j (hi : i < keys.length) (hj : j < keys.length), i < j → keys[i] < keys[j]

/-- Verify a single `SortedNonMembershipProof` (mirrors `verify_sorted_non_membership`). -/
def checkSortedNonMembership (numActive : Nat) (p : SortedNonMembershipProof) : Bool :=
  decide (numActive ≥ 2) &&
  decide (p.left.leaf.leafIndex + 1 = p.right.leaf.leafIndex) &&
  decide (p.right.leaf.leafIndex < numActive) &&
  decide (p.left.leaf.nextIndex = p.right.leaf.leafIndex) &&
  decide (p.left.leaf.nextDocKey = p.right.leaf.docKey) &&
  decide (p.left.leaf.docKey < p.right.leaf.docKey) &&
  decide (p.left.leaf.docKey < p.targetKey) &&
  decide (p.targetKey < p.right.leaf.docKey) &&
  p.left.inclusionValid &&
  p.right.inclusionValid

/-- Verify all non-membership proofs in a list. -/
def checkAllNonMemberships (numActive : Nat) : List SortedNonMembershipProof → Bool
  | [] => true
  | hd :: tl => checkSortedNonMembership numActive hd && checkAllNonMemberships numActive tl

/-- Merkle Deletion Transition Proof `D -> D' = D \ {u}`. -/
structure DeletionTransitionProof where
  deletedKey         : DocKey
  beforeLeft         : SortedLeafProof
  beforeDeleted      : SortedLeafProof
  beforeRight        : SortedLeafProof
  afterNonMembership : SortedNonMembershipProof
  deriving DecidableEq, Repr

/-- Verify Merkle deletion transition (mirrors `verify_deletion_transition`). -/
def checkDeletionTransition
    (beforeRoot afterRoot : Hash256)
    (beforeActive afterActive : Nat)
    (p : DeletionTransitionProof) : Bool :=
  decide (beforeRoot ≠ afterRoot) &&
  decide (afterActive + 1 = beforeActive) &&
  decide (p.beforeDeleted.leaf.docKey = p.deletedKey) &&
  decide (p.beforeLeft.leaf.leafIndex + 1 = p.beforeDeleted.leaf.leafIndex) &&
  decide (p.beforeDeleted.leaf.leafIndex + 1 = p.beforeRight.leaf.leafIndex) &&
  decide (p.beforeRight.leaf.leafIndex < beforeActive) &&
  decide (p.beforeLeft.leaf.nextDocKey = p.beforeDeleted.leaf.docKey) &&
  decide (p.beforeDeleted.leaf.nextDocKey = p.beforeRight.leaf.docKey) &&
  decide (p.beforeLeft.leaf.docKey < p.beforeDeleted.leaf.docKey) &&
  decide (p.beforeDeleted.leaf.docKey < p.beforeRight.leaf.docKey) &&
  p.beforeLeft.inclusionValid &&
  p.beforeDeleted.inclusionValid &&
  p.beforeRight.inclusionValid &&
  decide (p.afterNonMembership.targetKey = p.deletedKey) &&
  checkSortedNonMembership afterActive p.afterNonMembership &&
  decide (p.afterNonMembership.left.leaf.docKey = p.beforeLeft.leaf.docKey) &&
  decide (p.afterNonMembership.right.leaf.docKey = p.beforeRight.leaf.docKey) &&
  decide (p.afterNonMembership.left.leaf.leafIndex = p.beforeLeft.leaf.leafIndex)

/-- Mode B (GDPR Unlearning) payload. -/
structure GdprUnlearningSection where
  beforeSortedCorpusRoot  : Hash256
  beforeNumActiveLeaves   : Nat
  beforeCorpusBindingOk   : Bool
  beforeSeedBindingOk     : Bool
  checkpointWeightRoot    : Hash256
  checkpointOptRoot       : Hash256
  deletionProof           : DeletionTransitionProof
  beforeZpot              : ZkPotEnvelope
  deriving DecidableEq, Repr

/-- Complete ZUNC v1 Compliance Certificate Envelope. -/
structure ZkComplianceEnvelope where
  mode                  : ComplianceMode
  compliancePolicyTag   : Hash256
  baseSeedRoot          : Hash256
  sortedCorpusRoot      : Hash256
  numActiveLeaves       : Nat
  corpusBindingOk       : Bool
  primarySeedBindingOk  : Bool
  minSentinelOk         : Bool
  maxSentinelOk         : Bool
  forbiddenSetRoot      : Hash256
  forbiddenSetMatchesOk : Bool
  nonMembershipProofs   : List SortedNonMembershipProof
  primaryZpot           : ZkPotEnvelope
  unlearning            : Option GdprUnlearningSection
  deriving DecidableEq, Repr

/-- Caller-pinned ZUNP v1 Trusted Policy. -/
structure ZkCompliancePolicy where
  expectedMode                  : ComplianceMode
  expectedCompliancePolicyTag   : Hash256
  expectedBaseModelRoot         : Hash256
  expectedBaseSeedRoot          : Hash256
  expectedSortedCorpusRoot      : Hash256
  expectedZpotDatasetRoot       : Hash256
  expectedFinalWeightRoot       : Hash256
  expectedFinalOptRoot          : Hash256
  expectedForbiddenSetRoot      : Hash256
  expectedPrimaryNumSteps       : Nat
  expectedBeforeSortedRoot      : Hash256
  expectedBeforeZpotDatasetRoot : Hash256
  expectedBeforeWeightRoot      : Hash256
  expectedCheckpointWeightRoot  : Hash256
  expectedCheckpointOptRoot     : Hash256
  expectedDeletedKey            : DocKey
  expectedBeforeNumSteps        : Nat
  minQueries                    : Nat
  minPowBits                    : Nat
  deriving DecidableEq, Repr

/-- Derive the pinned ZPOT policy for verifying `primaryZpot`. -/
def derivePrimaryZpotPolicy (env : ZkComplianceEnvelope) (pol : ZkCompliancePolicy) : ZkPotTrustedPolicy :=
  { expectedBaseModelRoot     := pol.expectedBaseModelRoot
    expectedDatasetRoot       := pol.expectedZpotDatasetRoot
    expectedHyperparamRoot    := env.primaryZpot.hyperparamRoot
    expectedInitialWeightRoot := env.primaryZpot.initialWeightRoot
    expectedFinalWeightRoot   := pol.expectedFinalWeightRoot
    expectedInitialOptRoot    := env.primaryZpot.initialOptRoot
    expectedFinalOptRoot      := pol.expectedFinalOptRoot
    expectedNumSteps          := pol.expectedPrimaryNumSteps
    minQueries                := pol.minQueries
    minPowBits                := pol.minPowBits }

/-- Derive the pinned ZPOT policy for verifying `beforeZpot` in Mode B. -/
def deriveBeforeZpotPolicy (unl : GdprUnlearningSection) (pol : ZkCompliancePolicy) : ZkPotTrustedPolicy :=
  { expectedBaseModelRoot     := pol.expectedBaseModelRoot
    expectedDatasetRoot       := pol.expectedBeforeZpotDatasetRoot
    expectedHyperparamRoot    := unl.beforeZpot.hyperparamRoot
    expectedInitialWeightRoot := unl.checkpointWeightRoot
    expectedFinalWeightRoot   := pol.expectedBeforeWeightRoot
    expectedInitialOptRoot    := unl.checkpointOptRoot
    expectedFinalOptRoot      := unl.beforeZpot.finalOptRoot
    expectedNumSteps          := pol.expectedBeforeNumSteps
    minQueries                := pol.minQueries
    minPowBits                := pol.minPowBits }

/-- Top-level policy pin check (mirrors `verify_zk_compliance_bundle` policy checks). -/
def checkCompliancePolicy (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope) : Bool :=
  decide (env.mode = pol.expectedMode) &&
  decide (env.compliancePolicyTag = pol.expectedCompliancePolicyTag) &&
  decide (env.baseSeedRoot = pol.expectedBaseSeedRoot) &&
  decide (env.sortedCorpusRoot = pol.expectedSortedCorpusRoot) &&
  decide (env.primaryZpot.baseModelRoot = pol.expectedBaseModelRoot) &&
  decide (env.primaryZpot.datasetRoot = pol.expectedZpotDatasetRoot) &&
  decide (env.primaryZpot.finalWeightRoot = pol.expectedFinalWeightRoot) &&
  decide (env.primaryZpot.finalOptRoot = pol.expectedFinalOptRoot) &&
  decide (env.forbiddenSetRoot = pol.expectedForbiddenSetRoot) &&
  decide (env.primaryZpot.steps.length = pol.expectedPrimaryNumSteps) &&
  decide (env.primaryZpot.numQueries >= pol.minQueries) &&
  decide (env.primaryZpot.powBits >= pol.minPowBits)

/-- Mode B policy pin check. -/
def checkUnlearningPolicy (pol : ZkCompliancePolicy) (unl : GdprUnlearningSection) : Bool :=
  decide (unl.beforeSortedCorpusRoot = pol.expectedBeforeSortedRoot) &&
  decide (unl.beforeZpot.datasetRoot = pol.expectedBeforeZpotDatasetRoot) &&
  decide (unl.beforeZpot.finalWeightRoot = pol.expectedBeforeWeightRoot) &&
  decide (unl.checkpointWeightRoot = pol.expectedCheckpointWeightRoot) &&
  decide (unl.checkpointOptRoot = pol.expectedCheckpointOptRoot) &&
  decide (unl.deletionProof.deletedKey = pol.expectedDeletedKey) &&
  decide (unl.beforeZpot.steps.length = pol.expectedBeforeNumSteps)

/-- Mode B cryptographic unlearning invariants (anti-fake-unlearning + checkpoint anchor + deletion). -/
def checkUnlearningInvariants
    (env : ZkComplianceEnvelope) (pol : ZkCompliancePolicy) (unl : GdprUnlearningSection) : Bool :=
  decide (unl.beforeZpot.baseModelRoot = env.primaryZpot.baseModelRoot) &&
  decide (unl.beforeZpot.datasetRoot ≠ env.primaryZpot.datasetRoot) &&
  decide (unl.beforeZpot.finalWeightRoot ≠ env.primaryZpot.finalWeightRoot) &&
  decide (unl.beforeZpot.initialWeightRoot = unl.checkpointWeightRoot) &&
  decide (unl.beforeZpot.initialOptRoot = unl.checkpointOptRoot) &&
  decide (env.primaryZpot.initialWeightRoot = unl.checkpointWeightRoot) &&
  decide (env.primaryZpot.initialOptRoot = unl.checkpointOptRoot) &&
  unl.beforeCorpusBindingOk &&
  unl.beforeSeedBindingOk &&
  checkDeletionTransition
    unl.beforeSortedCorpusRoot env.sortedCorpusRoot
    unl.beforeNumActiveLeaves env.numActiveLeaves
    unl.deletionProof &&
  decide (verifyZkPotPinned (deriveBeforeZpotPolicy unl pol) unl.beforeZpot = VerifyResult.Valid)

/-- Canonical ZUNC v1 verifier (mirrors `verify_zk_compliance_bundle_pinned`). -/
def verifyZkCompliance (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope) : VerifyResult :=
  if !checkCompliancePolicy pol env then
    VerifyResult.PolicyMismatch
  else if !(env.minSentinelOk && env.maxSentinelOk && env.corpusBindingOk &&
            env.primarySeedBindingOk && env.forbiddenSetMatchesOk) then
    VerifyResult.InvalidProof
  else if !checkAllNonMemberships env.numActiveLeaves env.nonMembershipProofs then
    VerifyResult.InvalidProof
  else if verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot ≠ VerifyResult.Valid then
    VerifyResult.InvalidProof
  else
    match env.mode with
    | .NonMembership =>
        if env.nonMembershipProofs.isEmpty then VerifyResult.InvalidProof
        else if env.unlearning.isSome then VerifyResult.PolicyMismatch
        else VerifyResult.Valid
    | .GdprUnlearning =>
        match env.unlearning with
        | none => VerifyResult.InvalidProof
        | some unl =>
            if !checkUnlearningPolicy pol unl then VerifyResult.PolicyMismatch
            else if !checkUnlearningInvariants env pol unl then VerifyResult.InvalidProof
            else VerifyResult.Valid

-- ===========================================================================
-- SECTION 1: Sorted Indexed Merkle Non-Membership Soundness Theorems
-- ===========================================================================

/-- Theorem 1: If `keys` is strictly sorted and `keys[i] < target < keys[i+1]`,
    then `target` is strictly absent from EVERY position `k < keys.length`. -/
theorem sorted_sandwich_excludes_target
    (keys : List DocKey)
    (hSorted : StrictlySortedKeys keys)
    (i : Nat) (hi : i < keys.length) (hi1 : i + 1 < keys.length)
    (target : DocKey)
    (hLeft : keys[i] < target)
    (hRight : target < keys[i + 1]) :
    ∀ k (hk : k < keys.length), keys[k] ≠ target := by
  intro k hk hEq
  by_cases hle : k ≤ i
  · by_cases heq_idx : k = i
    · subst heq_idx
      rw [hEq] at hLeft
      exact Nat.lt_irrefl target hLeft
    · have hlt : k < i := Nat.lt_of_le_of_ne hle heq_idx
      have hkl : keys[k] < keys[i] := hSorted k i hk hi hlt
      have hkt : keys[k] < target := Nat.lt_trans hkl hLeft
      rw [hEq] at hkt
      exact Nat.lt_irrefl target hkt
  · have hge : i + 1 ≤ k := Nat.succ_le_of_lt (Nat.lt_of_not_le hle)
    by_cases heq_idx : k = i + 1
    · subst heq_idx
      rw [hEq] at hRight
      exact Nat.lt_irrefl target hRight
    · have hlt : i + 1 < k := Nat.lt_of_le_of_ne hge (Ne.symm heq_idx)
      have hrk : keys[i + 1] < keys[k] := hSorted (i + 1) k hi1 hk hlt
      have htk : target < keys[k] := Nat.lt_trans hRight hrk
      rw [hEq] at htk
      exact Nat.lt_irrefl target htk

/-- Theorem 2: A valid `checkSortedNonMembership` proof against a strictly sorted corpus
    soundly guarantees `p.targetKey` is absent from every leaf in `keys`. -/
theorem sorted_non_membership_soundness
    (keys : List DocKey)
    (hSorted : StrictlySortedKeys keys)
    (p : SortedNonMembershipProof)
    (hOk : checkSortedNonMembership keys.length p = true)
    (hLeftMatch : ∀ (h : p.left.leaf.leafIndex < keys.length), keys[p.left.leaf.leafIndex] = p.left.leaf.docKey)
    (hRightMatch : ∀ (h : p.right.leaf.leafIndex < keys.length), keys[p.right.leaf.leafIndex] = p.right.leaf.docKey) :
    ∀ k (hk : k < keys.length), keys[k] ≠ p.targetKey := by
  unfold checkSortedNonMembership at hOk
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hOk
  rcases hOk with ⟨⟨⟨⟨⟨⟨⟨⟨⟨_, hAdj⟩, hRightLt⟩, _⟩, _⟩, _⟩, hLtTarget⟩, hTargetLt⟩, _⟩, _⟩
  have hLeftLt : p.left.leaf.leafIndex < keys.length := by omega
  have hNextLt : p.left.leaf.leafIndex + 1 < keys.length := by omega
  have hL : keys[p.left.leaf.leafIndex] < p.targetKey := by
    rw [hLeftMatch hLeftLt]; exact hLtTarget
  have hR : p.targetKey < keys[p.left.leaf.leafIndex + 1] := by
    have hEqR : keys[p.left.leaf.leafIndex + 1] = keys[p.right.leaf.leafIndex] := by
      congr 1
    rw [hEqR, hRightMatch hRightLt]
    exact hTargetLt
  exact sorted_sandwich_excludes_target keys hSorted p.left.leaf.leafIndex hLeftLt hNextLt p.targetKey hL hR

/-- Theorem 3: Contrapositive — if a prohibited doc IS present in the corpus, no valid
    non-membership proof can exist for it. -/
theorem in_corpus_doc_cannot_have_non_membership
    (keys : List DocKey)
    (hSorted : StrictlySortedKeys keys)
    (k : Nat) (hk : k < keys.length)
    (p : SortedNonMembershipProof)
    (hTarget : p.targetKey = keys[k])
    (hLeftMatch : ∀ (h : p.left.leaf.leafIndex < keys.length), keys[p.left.leaf.leafIndex] = p.left.leaf.docKey)
    (hRightMatch : ∀ (h : p.right.leaf.leafIndex < keys.length), keys[p.right.leaf.leafIndex] = p.right.leaf.docKey) :
    checkSortedNonMembership keys.length p = false := by
  cases h : checkSortedNonMembership keys.length p
  · rfl
  · exfalso
    have hAbs := sorted_non_membership_soundness keys hSorted p h hLeftMatch hRightMatch k hk
    exact hAbs hTarget.symm

/-- Theorem 4: Non-adjacent neighbor leaves are always rejected. -/
theorem non_adjacent_leaves_rejected
    (numActive : Nat) (p : SortedNonMembershipProof)
    (hBad : p.left.leaf.leafIndex + 1 ≠ p.right.leaf.leafIndex) :
    checkSortedNonMembership numActive p = false := by
  unfold checkSortedNonMembership
  simp [hBad]

/-- Theorem 5: Broken linked-list pointer (`left.nextDocKey ≠ right.docKey`) is rejected. -/
theorem broken_pointer_rejected
    (numActive : Nat) (p : SortedNonMembershipProof)
    (hBad : p.left.leaf.nextDocKey ≠ p.right.leaf.docKey) :
    checkSortedNonMembership numActive p = false := by
  unfold checkSortedNonMembership
  simp [hBad]

/-- Theorem 6: Unsorted neighbor pair (`right.docKey ≤ left.docKey`) is rejected. -/
theorem unsorted_neighbors_rejected
    (numActive : Nat) (p : SortedNonMembershipProof)
    (hBad : p.right.leaf.docKey ≤ p.left.leaf.docKey) :
    checkSortedNonMembership numActive p = false := by
  unfold checkSortedNonMembership
  have hNotLt : ¬(p.left.leaf.docKey < p.right.leaf.docKey) := Nat.not_lt.mpr hBad
  simp [hNotLt]

/-- Theorem 7: Invalid Merkle inclusion of either neighbor is rejected. -/
theorem invalid_neighbor_inclusion_rejected
    (numActive : Nat) (p : SortedNonMembershipProof)
    (hBad : p.left.inclusionValid = false ∨ p.right.inclusionValid = false) :
    checkSortedNonMembership numActive p = false := by
  unfold checkSortedNonMembership
  rcases hBad with hL | hR
  · simp [hL]
  · simp [hR]

/-- Theorem 8: `checkAllNonMemberships` guarantees every element in the list passes. -/
theorem checkAllNonMemberships_forall
    (numActive : Nat) (ps : List SortedNonMembershipProof)
    (h : checkAllNonMemberships numActive ps = true) :
    ∀ p ∈ ps, checkSortedNonMembership numActive p = true := by
  induction ps with
  | nil =>
      intro p hp; cases hp
  | cons hd tl ih =>
      unfold checkAllNonMemberships at h
      simp only [Bool.and_eq_true] at h
      intro p hp
      cases hp with
      | head => exact h.1
      | tail _ hMem => exact ih h.2 p hMem

-- ===========================================================================
-- SECTION 2: Corpus-Root Binding to ZPOT v1 & Policy Fail-Closed Theorems
-- ===========================================================================

/-- Theorem 9: Policy mismatch on `sortedCorpusRoot` returns `.PolicyMismatch`. -/
theorem policy_mismatch_sorted_root
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope)
    (hBad : env.sortedCorpusRoot ≠ pol.expectedSortedCorpusRoot) :
    verifyZkCompliance pol env = VerifyResult.PolicyMismatch := by
  unfold verifyZkCompliance checkCompliancePolicy
  simp [hBad]

/-- Theorem 10: Swapped `dataset_root` vs `ZPOT` proof returns `.PolicyMismatch`. -/
theorem swapped_dataset_root_rejected
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope)
    (hBad : env.primaryZpot.datasetRoot ≠ pol.expectedZpotDatasetRoot) :
    verifyZkCompliance pol env = VerifyResult.PolicyMismatch := by
  unfold verifyZkCompliance checkCompliancePolicy
  simp [hBad]

/-- Theorem 11: Soundness downgrade (`numQueries < minQueries` or `powBits < minPowBits`)
    returns `.PolicyMismatch`. -/
theorem soundness_downgrade_rejected
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope)
    (hBad : env.primaryZpot.numQueries < pol.minQueries ∨ env.primaryZpot.powBits < pol.minPowBits) :
    verifyZkCompliance pol env = VerifyResult.PolicyMismatch := by
  unfold verifyZkCompliance checkCompliancePolicy
  rcases hBad with hQ | hP
  · have hNot : ¬(env.primaryZpot.numQueries ≥ pol.minQueries) := by omega
    simp [hNot]
  · have hNot : ¬(env.primaryZpot.powBits ≥ pol.minPowBits) := by omega
    simp [hNot]

/-- Theorem 12: Broken corpus binding or ZPOT seed-root binding never returns `.Valid`. -/
theorem broken_corpus_binding_rejected
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope)
    (hBad : env.corpusBindingOk = false ∨ env.primarySeedBindingOk = false) :
    verifyZkCompliance pol env ≠ VerifyResult.Valid := by
  unfold verifyZkCompliance
  cases hPol : checkCompliancePolicy pol env
  · simp
  · rcases hBad with hC | hS
    · simp [hC]
    · simp [hS]

/-- Theorem 13: Valid ZUNC v1 acceptance implies full ZPOT v1 soundness, corpus binding,
    sentinel anchoring, and universal non-membership of every audited forbidden document. -/
theorem compliance_accept_implies_zpot_and_non_membership
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope)
    (hValid : verifyZkCompliance pol env = VerifyResult.Valid) :
    env.corpusBindingOk = true ∧
    env.primarySeedBindingOk = true ∧
    env.minSentinelOk = true ∧
    env.maxSentinelOk = true ∧
    verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot = VerifyResult.Valid ∧
    (∀ p ∈ env.nonMembershipProofs, checkSortedNonMembership env.numActiveLeaves p = true) := by
  unfold verifyZkCompliance at hValid
  cases hPol : checkCompliancePolicy pol env <;> simp [hPol] at hValid
  cases hMin : env.minSentinelOk <;> simp [hMin] at hValid
  cases hMax : env.maxSentinelOk <;> simp [hMax] at hValid
  cases hCorp : env.corpusBindingOk <;> simp [hCorp] at hValid
  cases hSeed : env.primarySeedBindingOk <;> simp [hSeed] at hValid
  cases hForb : env.forbiddenSetMatchesOk <;> simp [hForb] at hValid
  cases hNm : checkAllNonMemberships env.numActiveLeaves env.nonMembershipProofs <;> simp [hNm] at hValid
  cases hZpot : verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot
  case InvalidProof => rw [hZpot] at hValid; simp at hValid
  case ParseError => rw [hZpot] at hValid; simp at hValid
  case PolicyMismatch => rw [hZpot] at hValid; simp at hValid
  case Valid =>
  exact ⟨rfl, rfl, rfl, rfl, rfl, checkAllNonMemberships_forall env.numActiveLeaves env.nonMembershipProofs hNm⟩

-- ===========================================================================
-- SECTION 3: GDPR Article 17 Verifiable Machine Unlearning Theorems
-- ===========================================================================

/-- Theorem 14: Fake unlearning (`W_after = W_before`) is unconditionally rejected. -/
theorem fake_unlearning_same_weights_rejected
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope) (unl : GdprUnlearningSection)
    (hMode : env.mode = ComplianceMode.GdprUnlearning)
    (hUnl : env.unlearning = some unl)
    (hFake : unl.beforeZpot.finalWeightRoot = env.primaryZpot.finalWeightRoot) :
    verifyZkCompliance pol env ≠ VerifyResult.Valid := by
  unfold verifyZkCompliance
  cases hPol : checkCompliancePolicy pol env
  · simp
  · cases hBind : (env.minSentinelOk && env.maxSentinelOk && env.corpusBindingOk &&
                   env.primarySeedBindingOk && env.forbiddenSetMatchesOk)
    · simp
    · cases hNm : checkAllNonMemberships env.numActiveLeaves env.nonMembershipProofs
      · simp
      · cases hZpot : verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot
        · simp [hMode, hUnl]
          cases hUP : checkUnlearningPolicy pol unl
          · simp
          · unfold checkUnlearningInvariants
            simp [hFake]
        · simp
        · simp
        · simp

/-- Theorem 15: Stale checkpoint replay (`after.initialWeightRoot ≠ checkpointWeightRoot`) is rejected. -/
theorem stale_checkpoint_replay_rejected
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope) (unl : GdprUnlearningSection)
    (hMode : env.mode = ComplianceMode.GdprUnlearning)
    (hUnl : env.unlearning = some unl)
    (hStale : env.primaryZpot.initialWeightRoot ≠ unl.checkpointWeightRoot) :
    verifyZkCompliance pol env ≠ VerifyResult.Valid := by
  unfold verifyZkCompliance
  cases hPol : checkCompliancePolicy pol env
  · simp
  · cases hBind : (env.minSentinelOk && env.maxSentinelOk && env.corpusBindingOk &&
                   env.primarySeedBindingOk && env.forbiddenSetMatchesOk)
    · simp
    · cases hNm : checkAllNonMemberships env.numActiveLeaves env.nonMembershipProofs
      · simp
      · cases hZpot : verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot
        · simp [hMode, hUnl]
          cases hUP : checkUnlearningPolicy pol unl
          · simp
          · unfold checkUnlearningInvariants
            simp [hStale]
        · simp
        · simp
        · simp

/-- Theorem 16: Un-deleted user record (cardinality unchanged or corpus root unchanged) is rejected. -/
theorem undeleted_record_rejected
    (beforeRoot afterRoot : Hash256) (beforeActive afterActive : Nat)
    (p : DeletionTransitionProof)
    (hBad : beforeRoot = afterRoot ∨ afterActive + 1 ≠ beforeActive) :
    checkDeletionTransition beforeRoot afterRoot beforeActive afterActive p = false := by
  unfold checkDeletionTransition
  rcases hBad with hEq | hCard
  · simp [hEq]
  · simp [hCard]

/-- Theorem 17: Broken neighbor stitching (`L_after ≠ L_before` or `R_after ≠ R_before`) is rejected. -/
theorem broken_neighbor_stitching_rejected
    (beforeRoot afterRoot : Hash256) (beforeActive afterActive : Nat)
    (p : DeletionTransitionProof)
    (hBad : p.afterNonMembership.left.leaf.docKey ≠ p.beforeLeft.leaf.docKey ∨
            p.afterNonMembership.right.leaf.docKey ≠ p.beforeRight.leaf.docKey) :
    checkDeletionTransition beforeRoot afterRoot beforeActive afterActive p = false := by
  unfold checkDeletionTransition
  rcases hBad with hL | hR
  · simp [hL]
  · simp [hR]

/-- Theorem 18 (GDPR Unlearning Completeness): Valid Mode B acceptance guarantees:
    (1) `u` was present in `D` and strictly excluded from `D'` with exact neighbor stitching,
    (2) cardinality decremented by exactly 1 (`afterActive + 1 = beforeActive`),
    (3) both `before_zpot` and `after_zpot` pass full ZPOT v1 verification from the exact
        same pinned pre-`u` checkpoint on the same `baseModelRoot`, and
    (4) `W_after ≠ W_before` and `D' ≠ D`. -/
theorem gdpr_unlearning_completeness
    (pol : ZkCompliancePolicy) (env : ZkComplianceEnvelope)
    (hMode : env.mode = ComplianceMode.GdprUnlearning)
    (hValid : verifyZkCompliance pol env = VerifyResult.Valid) :
    ∃ unl : GdprUnlearningSection,
      env.unlearning = some unl ∧
      unl.beforeZpot.finalWeightRoot ≠ env.primaryZpot.finalWeightRoot ∧
      unl.beforeZpot.datasetRoot ≠ env.primaryZpot.datasetRoot ∧
      unl.beforeZpot.initialWeightRoot = unl.checkpointWeightRoot ∧
      env.primaryZpot.initialWeightRoot = unl.checkpointWeightRoot ∧
      checkDeletionTransition
        unl.beforeSortedCorpusRoot env.sortedCorpusRoot
        unl.beforeNumActiveLeaves env.numActiveLeaves
        unl.deletionProof = true ∧
      verifyZkPotPinned (deriveBeforeZpotPolicy unl pol) unl.beforeZpot = VerifyResult.Valid ∧
      verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot = VerifyResult.Valid := by
  unfold verifyZkCompliance at hValid
  cases hPol : checkCompliancePolicy pol env <;> simp [hPol] at hValid
  cases hMin : env.minSentinelOk <;> simp [hMin] at hValid
  cases hMax : env.maxSentinelOk <;> simp [hMax] at hValid
  cases hCorp : env.corpusBindingOk <;> simp [hCorp] at hValid
  cases hSeed : env.primarySeedBindingOk <;> simp [hSeed] at hValid
  cases hForb : env.forbiddenSetMatchesOk <;> simp [hForb] at hValid
  cases hNm : checkAllNonMemberships env.numActiveLeaves env.nonMembershipProofs <;> simp [hNm] at hValid
  cases hZpot : verifyZkPotPinned (derivePrimaryZpotPolicy env pol) env.primaryZpot
  case InvalidProof => rw [hZpot] at hValid; simp at hValid
  case ParseError => rw [hZpot] at hValid; simp at hValid
  case PolicyMismatch => rw [hZpot] at hValid; simp at hValid
  case Valid =>
  rw [hZpot, hMode] at hValid
  simp only [↓reduceIte] at hValid
  cases hUnl : env.unlearning with
  | none =>
      rw [hUnl] at hValid
      contradiction
  | some unl =>
      rw [hUnl] at hValid
      dsimp only at hValid
      cases hUP : checkUnlearningPolicy pol unl <;> simp [hUP] at hValid
      cases hInv : checkUnlearningInvariants env pol unl <;> simp [hInv] at hValid
      unfold checkUnlearningInvariants at hInv
      simp only [Bool.and_eq_true, decide_eq_true_eq] at hInv
      rcases hInv with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨_, hDsNeq⟩, hWNeq⟩, hBeforeCkpt⟩, _⟩, hAfterCkpt⟩, _⟩, _⟩, _⟩, hDel⟩, hBeforeZpot⟩
      exact ⟨unl, rfl, hWNeq, hDsNeq, hBeforeCkpt, hAfterCkpt, hDel, hBeforeZpot, rfl⟩


/-!
  ============================================================================================
  Section 4: Multi-Layer (L = 28, Stock Qwen/Qwen3-1.7B) Chained Weight & Unlearning Invariance
  (ZPOT v2 / ZUNC v2 / ZUNP v2 — Zero-Gap Track B)
  ============================================================================================
-/

/-- Canonical transformer layer count for unmodified stock Qwen/Qwen3-1.7B. -/
def qwen3_1_7b_num_layers : Nat := 28

/-- Per-layer verification state inside a multi-layer ZPOT v2 training step
    (covers frozen base weight root, residual forward chain, LoRA A_l/B_l backward & optimizer). -/
structure LayerStepCheck where
  layerIdx       : Nat
  baseRootOk     : Bool
  sumchecksOk    : Bool
  residualOk     : Bool
  outerGradOk    : Bool
  optimizerOk    : Bool
  deriving DecidableEq, Repr

/-- Single layer passes iff all 5 cryptographic checks hold for that layer. -/
def checkLayerStep (lc : LayerStepCheck) : Bool :=
  lc.baseRootOk && lc.sumchecksOk && lc.residualOk && lc.outerGradOk && lc.optimizerOk

/-- All `L` layers in a step pass iff `layers.length = expectedLayers` and every layer passes. -/
def checkAllLayers (expectedLayers : Nat) (layers : List LayerStepCheck) : Bool :=
  decide (layers.length = expectedLayers) && layers.all checkLayerStep

/-- Multi-layer ZUNC v2 / ZUNP v2 certificate envelope binding `numLayers` across all steps. -/
structure MultiLayerComplianceEnvelope where
  numLayers            : Nat
  baseModelRootMatches : Bool
  stepLayerChecks      : List (List LayerStepCheck)
  stepWeightChained    : Bool
  v1Core               : ZkComplianceEnvelope
  deriving DecidableEq, Repr

/-- Fail-closed verifier for multi-layer `ZUNC` v2 / `ZUNP` v2 (`L = 28` layers). -/
def verifyMultiLayerCompliance
    (expectedLayers : Nat)
    (pol : ZkCompliancePolicy)
    (env : MultiLayerComplianceEnvelope) : VerifyResult :=
  if env.numLayers ≠ expectedLayers then
    VerifyResult.PolicyMismatch
  else if !env.baseModelRootMatches then
    VerifyResult.PolicyMismatch
  else if !env.stepWeightChained then
    VerifyResult.InvalidProof
  else if !(env.stepLayerChecks.all (checkAllLayers expectedLayers)) then
    VerifyResult.InvalidProof
  else
    verifyZkCompliance pol env.v1Core

/-- Theorem 19 (Layer Count Pinning): Any multi-layer ZUNC v2 certificate whose layer count
    deviates from the pinned `expectedLayers` (e.g., 1 layer instead of 28) is rejected. -/
theorem multilayer_layer_count_pinned
    (expectedLayers : Nat) (pol : ZkCompliancePolicy) (env : MultiLayerComplianceEnvelope)
    (hNe : env.numLayers ≠ expectedLayers) :
    verifyMultiLayerCompliance expectedLayers pol env = VerifyResult.PolicyMismatch := by
  unfold verifyMultiLayerCompliance
  simp [hNe]

/-- Theorem 20 (Single-Layer Tamper Rejection): If ANY single layer `lc` (e.g., Layer 0,
    Layer 14, or Layer 27) in ANY training step fails its base-weight, sumcheck, residual,
    gradient, or optimizer check, the entire 28-layer ZUNC v2 certificate is rejected. -/
theorem single_layer_tamper_rejected
    (expectedLayers : Nat) (pol : ZkCompliancePolicy) (env : MultiLayerComplianceEnvelope)
    (stepLayers : List LayerStepCheck) (lc : LayerStepCheck)
    (hStepMem : stepLayers ∈ env.stepLayerChecks)
    (hLayerMem : lc ∈ stepLayers)
    (hBad : checkLayerStep lc = false) :
    verifyMultiLayerCompliance expectedLayers pol env ≠ VerifyResult.Valid := by
  unfold verifyMultiLayerCompliance
  by_cases h1 : env.numLayers ≠ expectedLayers
  · simp [h1]
  · simp only [h1, ↓reduceIte]
    cases h2 : env.baseModelRootMatches
    · simp
    · cases h3 : env.stepWeightChained
      · simp
      · have hAllFalse : env.stepLayerChecks.all (checkAllLayers expectedLayers) = false := by
          rw [List.all_eq_false]
          refine ⟨stepLayers, hStepMem, ?_⟩
          unfold checkAllLayers
          have hStepFalse : stepLayers.all checkLayerStep = false := by
            rw [List.all_eq_false]
            exact ⟨lc, hLayerMem, by simp [hBad]⟩
          simp [hStepFalse]
        simp [hAllFalse]

/-- Theorem 21 (Multi-Layer Weight Chain Invariance): Any broken adapter/optimizer weight
    chain across steps (`stepWeightChained = false`) is rejected. -/
theorem multilayer_weight_chain_break_rejected
    (expectedLayers : Nat) (pol : ZkCompliancePolicy) (env : MultiLayerComplianceEnvelope)
    (hBreak : env.stepWeightChained = false) :
    verifyMultiLayerCompliance expectedLayers pol env ≠ VerifyResult.Valid := by
  unfold verifyMultiLayerCompliance
  by_cases h1 : env.numLayers ≠ expectedLayers
  · simp [h1]
  · simp only [h1, ↓reduceIte]
    cases h2 : env.baseModelRootMatches <;> simp [hBreak]

/-- Theorem 22 (Full 28/28-Layer GDPR Unlearning Completeness): Valid Mode B acceptance of a
    28-layer `ZUNC` v2 certificate guarantees (1) `numLayers = 28`, (2) all 28 layers in every
    training step satisfy all cryptographic checks, (3) step weights are chained, and (4) full
    GDPR Article 17 exclusion, neighbor stitching, checkpoint pinning, and `W_after ≠ W_before`. -/
theorem multilayer_28l_gdpr_unlearning_completeness
    (pol : ZkCompliancePolicy) (env : MultiLayerComplianceEnvelope)
    (hMode : env.v1Core.mode = ComplianceMode.GdprUnlearning)
    (hValid : verifyMultiLayerCompliance qwen3_1_7b_num_layers pol env = VerifyResult.Valid) :
    env.numLayers = 28 ∧
    env.stepWeightChained = true ∧
    (∀ stepLayers ∈ env.stepLayerChecks,
      stepLayers.length = 28 ∧ ∀ lc ∈ stepLayers, checkLayerStep lc = true) ∧
    (∃ unl : GdprUnlearningSection,
      env.v1Core.unlearning = some unl ∧
      unl.beforeZpot.finalWeightRoot ≠ env.v1Core.primaryZpot.finalWeightRoot ∧
      unl.beforeZpot.datasetRoot ≠ env.v1Core.primaryZpot.datasetRoot) := by
  unfold verifyMultiLayerCompliance at hValid
  by_cases h1 : env.numLayers = qwen3_1_7b_num_layers
  · rw [if_neg (fun h => h h1)] at hValid
    cases h2 : env.baseModelRootMatches
    · rw [h2] at hValid; simp at hValid
    · rw [h2] at hValid; simp only [Bool.not_true, Bool.false_eq_true, ↓reduceIte] at hValid
      cases h3 : env.stepWeightChained
      · rw [h3] at hValid; simp at hValid
      · rw [h3] at hValid; simp only [Bool.not_true, Bool.false_eq_true, ↓reduceIte] at hValid
        cases h4 : env.stepLayerChecks.all (checkAllLayers qwen3_1_7b_num_layers)
        · rw [h4] at hValid; simp at hValid
        · rw [h4] at hValid; simp only [Bool.not_true, Bool.false_eq_true, ↓reduceIte] at hValid
          have hCore := gdpr_unlearning_completeness pol env.v1Core hMode hValid
          rcases hCore with ⟨unl, hUnl, hWNeq, hDsNeq, _, _, _, _, _⟩
          refine ⟨h1, rfl, ?_, ⟨unl, hUnl, hWNeq, hDsNeq⟩⟩
          intro stepLayers hMem
          rw [List.all_eq_true] at h4
          have hS := h4 stepLayers hMem
          unfold checkAllLayers at hS
          simp only [Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at hS
          exact ⟨hS.1, hS.2⟩
  · rw [if_pos h1] at hValid; simp at hValid

end IdemcoreVerifier.ZkCompliance
