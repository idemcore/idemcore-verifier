import IdemcoreVerifier.Types

/-!
  Idemcore-ZK-Agent (Proof-of-Trajectory) Formal Verifier Specification — Summit 3.
  Machine-checked security theorems proving:
    1. Trajectory hash-chain binding (no reordering, omission, or substitution).
    2. Prerequisite ordering invariant (`initiateWireTransfer` implies prior verified
       `checkKycStatus` AND prior fresh `getFxQuote` within `fxFreshnessWindowMs`).
    3. Per-transaction & cumulative spend-cap invariant + mandatory human-approval gate.
    4. Combined master theorem `zk_agent_trajectory_soundness_and_policy_invariance`.

  All theorems are proved with pure Lean 4 core tactics (0 `sorry`, 0 custom axioms).
-/

namespace IdemcoreVerifier.ZkAgent

inductive ToolKind where
  | checkKycStatus
  | getFxQuote
  | initiateWireTransfer
  | sendComplianceAlert
  | unapproved (name : String)
  deriving DecidableEq, Repr

def toolAllowed : ToolKind -> Bool
  | ToolKind.checkKycStatus => true
  | ToolKind.getFxQuote => true
  | ToolKind.initiateWireTransfer => true
  | ToolKind.sendComplianceAlert => true
  | ToolKind.unapproved _ => false

structure AgentPolicy where
  singleTxLimitCents : Nat
  trajectoryTotalLimitCents : Nat
  humanApprovalThresholdCents : Nat
  fxFreshnessWindowMs : Nat
  expectedModelWeightRoot : Hash256
  deriving DecidableEq, Repr

structure AgentStep where
  stepIndex : Nat
  prevRoot : Hash256
  nextRoot : Hash256
  modelWeightRoot : Hash256
  tool : ToolKind
  amountCents : Nat
  timestampMs : Nat
  zkTlsValid : Bool
  kycDisclosedVerified : Bool
  fxQuoteDisclosed : Bool
  zkPoeValid : Bool
  beneficiaryMemberValid : Bool
  humanApprovalValid : Bool
  noSecretEgress : Bool
  stepHashOk : Bool
  deriving DecidableEq, Repr

structure AgentState where
  curRoot : Hash256
  nextIndex : Nat
  cumulativeSpend : Nat
  kycVerified : Bool
  lastFxTs : Option Nat
  deriving DecidableEq, Repr

def initState (genesisRoot : Hash256) : AgentState :=
  { curRoot := genesisRoot
    nextIndex := 0
    cumulativeSpend := 0
    kycVerified := false
    lastFxTs := none }

def freshFx (pol : AgentPolicy) (lastFxTs : Option Nat) (nowMs : Nat) : Bool :=
  match lastFxTs with
  | none => false
  | some fxTs => decide (fxTs <= nowMs) && decide (nowMs - fxTs <= pol.fxFreshnessWindowMs)

def stepOk (pol : AgentPolicy) (st : AgentState) (s : AgentStep) : Bool :=
  decide (s.stepIndex = st.nextIndex) &&
  decide (s.prevRoot = st.curRoot) &&
  s.stepHashOk &&
  decide (s.modelWeightRoot = pol.expectedModelWeightRoot) &&
  s.zkTlsValid &&
  s.zkPoeValid &&
  s.noSecretEgress &&
  toolAllowed s.tool &&
  decide (s.amountCents <= pol.singleTxLimitCents) &&
  decide (st.cumulativeSpend + s.amountCents <= pol.trajectoryTotalLimitCents) &&
  (if s.amountCents > pol.humanApprovalThresholdCents then s.humanApprovalValid else true) &&
  (if s.tool == ToolKind.initiateWireTransfer then
      s.beneficiaryMemberValid && st.kycVerified && freshFx pol st.lastFxTs s.timestampMs
   else true)

def advanceState (st : AgentState) (s : AgentStep) : AgentState :=
  { curRoot := s.nextRoot
    nextIndex := st.nextIndex + 1
    cumulativeSpend := st.cumulativeSpend + s.amountCents
    kycVerified :=
      if s.tool == ToolKind.checkKycStatus && s.kycDisclosedVerified then true
      else st.kycVerified
    lastFxTs :=
      if s.tool == ToolKind.getFxQuote && s.fxQuoteDisclosed then some s.timestampMs
      else st.lastFxTs }

def verifySteps (pol : AgentPolicy) (st : AgentState) : List AgentStep -> Option AgentState
  | [] => some st
  | s :: rest =>
      if stepOk pol st s then
        verifySteps pol (advanceState st s) rest
      else
        none

def verifyTrajectory (pol : AgentPolicy) (genesisRoot finalRoot : Hash256) (steps : List AgentStep) : Bool :=
  match verifySteps pol (initState genesisRoot) steps with
  | some finalSt => decide (finalSt.curRoot = finalRoot)
  | none => false

/-- Unpack `stepOk = true` into its individual security conjuncts. -/
theorem stepOk_implies (pol : AgentPolicy) (st : AgentState) (s : AgentStep)
    (h : stepOk pol st s = true) :
    s.stepIndex = st.nextIndex ∧
    s.prevRoot = st.curRoot ∧
    s.stepHashOk = true ∧
    s.modelWeightRoot = pol.expectedModelWeightRoot ∧
    s.zkTlsValid = true ∧
    s.zkPoeValid = true ∧
    s.noSecretEgress = true ∧
    toolAllowed s.tool = true ∧
    s.amountCents <= pol.singleTxLimitCents ∧
    st.cumulativeSpend + s.amountCents <= pol.trajectoryTotalLimitCents ∧
    (s.amountCents > pol.humanApprovalThresholdCents -> s.humanApprovalValid = true) ∧
    (s.tool = ToolKind.initiateWireTransfer ->
      s.beneficiaryMemberValid = true ∧ st.kycVerified = true ∧ freshFx pol st.lastFxTs s.timestampMs = true) := by
  unfold stepOk at h
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩, h12⟩
  refine ⟨h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, ?_, ?_⟩
  · intro hGt
    simp [hGt] at h11
    exact h11
  · intro hWire
    simp [hWire] at h12
    exact ⟨h12.1.1, h12.1.2, h12.2⟩

/-- Adjacent chain continuity predicate for a list of trajectory steps. -/
def chainAdjacent : List AgentStep -> Prop
  | [] => True
  | [_] => True
  | s1 :: s2 :: rest =>
      s2.prevRoot = s1.nextRoot ∧ s2.stepIndex = s1.stepIndex + 1 ∧ chainAdjacent (s2 :: rest)

/-- **Theorem 1 (Trajectory Hash-Chain Binding):**
    If `verifySteps` succeeds on `steps`, then every step's hash transition is valid,
    adjacent steps are strictly hash-chained (`s2.prevRoot = s1.nextRoot`, `s2.stepIndex = s1.stepIndex + 1`),
    and the first step (if any) binds directly to `st.curRoot` and `st.nextIndex`. -/
theorem zk_agent_trajectory_hash_chain_binding
    (pol : AgentPolicy) (st finalSt : AgentState) (steps : List AgentStep)
    (hVer : verifySteps pol st steps = some finalSt) :
    chainAdjacent steps ∧
    (∀ s ∈ steps, s.stepHashOk = true) ∧
    (match steps with
      | [] => finalSt.curRoot = st.curRoot
      | s0 :: _ => s0.prevRoot = st.curRoot ∧ s0.stepIndex = st.nextIndex) := by
  induction steps generalizing st with
  | nil =>
      unfold verifySteps at hVer
      cases hVer
      exact ⟨trivial, (by intro _ h; cases h), rfl⟩
  | cons s rest ih =>
      unfold verifySteps at hVer
      cases hOk : stepOk pol st s with
      | false => simp [hOk] at hVer
      | true =>
          simp [hOk] at hVer
          have hParts := stepOk_implies pol st s hOk
          have ⟨hAdjRest, hHashRest, hHeadRest⟩ := ih (advanceState st s) hVer
          refine ⟨?_, ?_, ⟨hParts.2.1, hParts.1⟩⟩
          · cases rest with
            | nil => trivial
            | cons s2 tail =>
                simp [chainAdjacent, advanceState] at hHeadRest ⊢
                exact ⟨hHeadRest.1, by rw [hHeadRest.2, hParts.1], hAdjRest⟩
          · intro x hx
            cases hx with
            | head => exact hParts.2.2.1
            | tail _ hMem => exact hHashRest x hMem

/-- **Theorem 2 (Per-Tx & Cumulative Spend Cap + Mandatory Human-Approval Invariant):**
    If `verifySteps` succeeds from `st` with `st.cumulativeSpend <= pol.trajectoryTotalLimitCents`,
    then every step obeys `singleTxLimitCents`, final cumulative spend obeys `trajectoryTotalLimitCents`,
    and every step exceeding `humanApprovalThresholdCents` has `humanApprovalValid = true`. -/
theorem zk_agent_spend_cap_and_human_approval_invariant
    (pol : AgentPolicy) (st finalSt : AgentState) (steps : List AgentStep)
    (hInitCap : st.cumulativeSpend <= pol.trajectoryTotalLimitCents)
    (hVer : verifySteps pol st steps = some finalSt) :
    finalSt.cumulativeSpend <= pol.trajectoryTotalLimitCents ∧
    (∀ s ∈ steps,
      s.amountCents <= pol.singleTxLimitCents ∧
      (s.amountCents > pol.humanApprovalThresholdCents -> s.humanApprovalValid = true)) := by
  induction steps generalizing st with
  | nil =>
      unfold verifySteps at hVer
      cases hVer
      exact ⟨hInitCap, by intro _ h; cases h⟩
  | cons s rest ih =>
      unfold verifySteps at hVer
      cases hOk : stepOk pol st s with
      | false => simp [hOk] at hVer
      | true =>
          simp [hOk] at hVer
          have hParts := stepOk_implies pol st s hOk
          have hNextCap : (advanceState st s).cumulativeSpend <= pol.trajectoryTotalLimitCents := by
            simpa [advanceState] using hParts.2.2.2.2.2.2.2.2.2.1
          have ⟨hFinalCap, hRest⟩ := ih (advanceState st s) hNextCap hVer
          refine ⟨hFinalCap, ?_⟩
          intro x hx
          cases hx with
          | head => exact ⟨hParts.2.2.2.2.2.2.2.2.1, hParts.2.2.2.2.2.2.2.2.2.2.1⟩
          | tail _ hMem => exact hRest x hMem

/-- Helper: if a trajectory starts with `kycVerified = false` and `lastFxTs = none`,
    then reaching any `initiateWireTransfer` step guarantees that earlier steps in the prefix
    included both a verified `checkKycStatus` AND a verified `getFxQuote` within `fxFreshnessWindowMs`. -/
def stateBackedByPrefix (st : AgentState) (seen : List AgentStep) : Prop :=
  (st.kycVerified = true ->
    ∃ sKyc ∈ seen, sKyc.tool = ToolKind.checkKycStatus ∧ sKyc.kycDisclosedVerified = true ∧ sKyc.zkTlsValid = true) ∧
  (∀ fxTs, st.lastFxTs = some fxTs ->
    ∃ sFx ∈ seen, sFx.tool = ToolKind.getFxQuote ∧ sFx.fxQuoteDisclosed = true ∧ sFx.zkTlsValid = true ∧ sFx.timestampMs = fxTs)

theorem stateBackedByPrefix_advance
    (pol : AgentPolicy) (st : AgentState) (s : AgentStep) (seen : List AgentStep)
    (hInv : stateBackedByPrefix st seen)
    (hOk : stepOk pol st s = true) :
    stateBackedByPrefix (advanceState st s) (s :: seen) := by
  have hParts := stepOk_implies pol st s hOk
  have hTls : s.zkTlsValid = true := hParts.2.2.2.2.1
  constructor
  · intro hKyc
    unfold advanceState at hKyc
    dsimp at hKyc
    by_cases hCond : (s.tool == ToolKind.checkKycStatus && s.kycDisclosedVerified) = true
    · simp only [Bool.and_eq_true, beq_iff_eq] at hCond
      exact ⟨s, List.mem_cons_self _ _, hCond.1, hCond.2, hTls⟩
    · simp [hCond] at hKyc
      have ⟨sKyc, hMem, hRest⟩ := hInv.1 hKyc
      exact ⟨sKyc, List.mem_cons_of_mem s hMem, hRest⟩
  · intro fxTs hFx
    unfold advanceState at hFx
    dsimp at hFx
    by_cases hCond : (s.tool == ToolKind.getFxQuote && s.fxQuoteDisclosed) = true
    · simp [hCond] at hFx
      simp only [Bool.and_eq_true, beq_iff_eq] at hCond
      exact ⟨s, List.mem_cons_self _ _, hCond.1, hCond.2, hTls, hFx⟩
    · simp [hCond] at hFx
      have ⟨sFx, hMem, hRest⟩ := hInv.2 fxTs hFx
      exact ⟨sFx, List.mem_cons_of_mem s hMem, hRest⟩

theorem zk_agent_wire_prerequisite_aux
    (pol : AgentPolicy) (st finalSt : AgentState) (seen rest : List AgentStep)
    (hInv : stateBackedByPrefix st seen)
    (hVer : verifySteps pol st rest = some finalSt) :
    ∀ s ∈ rest, s.tool = ToolKind.initiateWireTransfer ->
      s.beneficiaryMemberValid = true ∧
      (∃ sKyc ∈ (rest ++ seen), sKyc.tool = ToolKind.checkKycStatus ∧ sKyc.kycDisclosedVerified = true ∧ sKyc.zkTlsValid = true) ∧
      (∃ sFx ∈ (rest ++ seen), sFx.tool = ToolKind.getFxQuote ∧ sFx.fxQuoteDisclosed = true ∧ sFx.zkTlsValid = true ∧
        sFx.timestampMs <= s.timestampMs ∧ s.timestampMs - sFx.timestampMs <= pol.fxFreshnessWindowMs) := by
  induction rest generalizing st seen with
  | nil =>
      intro _ hMem
      cases hMem
  | cons s tail ih =>
      unfold verifySteps at hVer
      cases hOk : stepOk pol st s with
      | false => simp [hOk] at hVer
      | true =>
          simp [hOk] at hVer
          have hParts := stepOk_implies pol st s hOk
          have hNextInv := stateBackedByPrefix_advance pol st s seen hInv hOk
          have hTail := ih (advanceState st s) (s :: seen) hNextInv hVer
          intro x hx hWire
          cases hx with
          | head =>
              have ⟨hBen, hKycTrue, hFresh⟩ := hParts.2.2.2.2.2.2.2.2.2.2.2 hWire
              have ⟨sKyc, hMemKyc, hKycProps⟩ := hInv.1 hKycTrue
              cases hLastFx : st.lastFxTs with
              | none =>
                  unfold freshFx at hFresh
                  simp [hLastFx] at hFresh
              | some fxTs =>
                  unfold freshFx at hFresh
                  simp [hLastFx, Bool.and_eq_true, decide_eq_true_eq] at hFresh
                  have ⟨sFx, hMemFx, hFxT, hFxD, hFxTls, hFxTsEq⟩ := hInv.2 fxTs hLastFx
                  refine ⟨hBen, ⟨sKyc, List.mem_append_right _ hMemKyc, hKycProps⟩,
                    ⟨sFx, List.mem_append_right _ hMemFx, hFxT, hFxD, hFxTls, ?_, ?_⟩⟩
                  · rw [hFxTsEq]; exact hFresh.1
                  · rw [hFxTsEq]; exact hFresh.2
          | tail _ hMemTail =>
              have ⟨hBen, ⟨sKyc, hMK, hPK⟩, ⟨sFx, hMF, hPF⟩⟩ := hTail x hMemTail hWire
              have liftMem : ∀ y, y ∈ (tail ++ (s :: seen)) -> y ∈ ((s :: tail) ++ seen) := by
                intro y hy
                simp only [List.mem_append, List.mem_cons] at hy ⊢
                rcases hy with hInTail | hEqS | hInSeen
                · exact Or.inl (Or.inr hInTail)
                · exact Or.inl (Or.inl hEqS)
                · exact Or.inr hInSeen
              exact ⟨hBen, ⟨sKyc, liftMem sKyc hMK, hPK⟩, ⟨sFx, liftMem sFx hMF, hPF⟩⟩

/-- **Theorem 3 (Prerequisite Ordering & Freshness Invariant):**
    In any accepted trajectory, every `initiateWireTransfer` step is backed by a verified
    beneficiary Merkle proof, a verified `checkKycStatus` (`kycDisclosedVerified = true`),
    and a verified `getFxQuote` within `pol.fxFreshnessWindowMs`. -/
theorem zk_agent_wire_transfer_prerequisite_invariant
    (pol : AgentPolicy) (genesisRoot finalRoot : Hash256) (steps : List AgentStep)
    (hValid : verifyTrajectory pol genesisRoot finalRoot steps = true) :
    ∀ s ∈ steps, s.tool = ToolKind.initiateWireTransfer ->
      s.beneficiaryMemberValid = true ∧
      (∃ sKyc ∈ steps, sKyc.tool = ToolKind.checkKycStatus ∧ sKyc.kycDisclosedVerified = true ∧ sKyc.zkTlsValid = true) ∧
      (∃ sFx ∈ steps, sFx.tool = ToolKind.getFxQuote ∧ sFx.fxQuoteDisclosed = true ∧ sFx.zkTlsValid = true ∧
        sFx.timestampMs <= s.timestampMs ∧ s.timestampMs - sFx.timestampMs <= pol.fxFreshnessWindowMs) := by
  unfold verifyTrajectory at hValid
  cases hVer : verifySteps pol (initState genesisRoot) steps with
  | none => simp [hVer] at hValid
  | some finalSt =>
      have hInitInv : stateBackedByPrefix (initState genesisRoot) [] := by
        constructor
        · intro h; simp [initState] at h
        · intro _ h; simp [initState] at h
      have hAux := zk_agent_wire_prerequisite_aux pol (initState genesisRoot) finalSt [] steps hInitInv hVer
      simpa using hAux

/-- Helper: per-step cryptographic & policy properties for every step in an accepted trajectory. -/
theorem verifySteps_all_step_props
    (pol : AgentPolicy) (st finalSt : AgentState) (steps : List AgentStep)
    (hVer : verifySteps pol st steps = some finalSt) :
    ∀ s ∈ steps,
      s.modelWeightRoot = pol.expectedModelWeightRoot ∧
      s.zkTlsValid = true ∧
      s.zkPoeValid = true ∧
      s.noSecretEgress = true ∧
      toolAllowed s.tool = true := by
  induction steps generalizing st with
  | nil => intro _ h; cases h
  | cons s rest ih =>
      unfold verifySteps at hVer
      cases hOk : stepOk pol st s with
      | false => simp [hOk] at hVer
      | true =>
          simp [hOk] at hVer
          have hP := stepOk_implies pol st s hOk
          have hR := ih (advanceState st s) hVer
          intro x hx
          cases hx with
          | head => exact ⟨hP.2.2.2.1, hP.2.2.2.2.1, hP.2.2.2.2.2.1, hP.2.2.2.2.2.2.1, hP.2.2.2.2.2.2.2.1⟩
          | tail _ hMem => exact hR x hMem

/-- **Theorem 4 (Master Theorem — `zk_agent_trajectory_soundness_and_policy_invariance`):**
    Any trajectory accepted by `verifyTrajectory pol genesisRoot finalRoot steps = true`
    simultaneously guarantees:
      (1) Hash-chain binding (`chainAdjacent`, valid step hashes, genesis-to-final root binding),
      (2) Per-tx & cumulative spend-cap compliance + mandatory human co-signature above threshold,
      (3) Wire-transfer prerequisite ordering (verified KYC + fresh FX quote within window + beneficiary Merkle proof),
      (4) Tool allowlist, zero secret egress, valid zkTLS + ZK-PoE proofs, and pinned `modelWeightRoot`. -/
theorem zk_agent_trajectory_soundness_and_policy_invariance
    (pol : AgentPolicy) (genesisRoot finalRoot : Hash256) (steps : List AgentStep)
    (hValid : verifyTrajectory pol genesisRoot finalRoot steps = true) :
    ∃ finalSt,
      verifySteps pol (initState genesisRoot) steps = some finalSt ∧
      finalSt.curRoot = finalRoot ∧
      chainAdjacent steps ∧
      finalSt.cumulativeSpend <= pol.trajectoryTotalLimitCents ∧
      (∀ s ∈ steps,
        s.stepHashOk = true ∧
        s.modelWeightRoot = pol.expectedModelWeightRoot ∧
        s.zkTlsValid = true ∧
        s.zkPoeValid = true ∧
        s.noSecretEgress = true ∧
        toolAllowed s.tool = true ∧
        s.amountCents <= pol.singleTxLimitCents ∧
        (s.amountCents > pol.humanApprovalThresholdCents -> s.humanApprovalValid = true)) ∧
      (∀ s ∈ steps, s.tool = ToolKind.initiateWireTransfer ->
        s.beneficiaryMemberValid = true ∧
        (∃ sKyc ∈ steps, sKyc.tool = ToolKind.checkKycStatus ∧ sKyc.kycDisclosedVerified = true ∧ sKyc.zkTlsValid = true) ∧
        (∃ sFx ∈ steps, sFx.tool = ToolKind.getFxQuote ∧ sFx.fxQuoteDisclosed = true ∧ sFx.zkTlsValid = true ∧
          sFx.timestampMs <= s.timestampMs ∧ s.timestampMs - sFx.timestampMs <= pol.fxFreshnessWindowMs)) := by
  have hPre := zk_agent_wire_transfer_prerequisite_invariant pol genesisRoot finalRoot steps hValid
  unfold verifyTrajectory at hValid
  cases hVer : verifySteps pol (initState genesisRoot) steps with
  | none => simp [hVer] at hValid
  | some finalSt =>
      simp [hVer, decide_eq_true_eq] at hValid
      have ⟨hAdj, hHashes, _⟩ := zk_agent_trajectory_hash_chain_binding pol (initState genesisRoot) finalSt steps hVer
      have ⟨hCap, hSpendSteps⟩ := zk_agent_spend_cap_and_human_approval_invariant pol (initState genesisRoot) finalSt steps (Nat.zero_le _) hVer
      have hStepProps := verifySteps_all_step_props pol (initState genesisRoot) finalSt steps hVer
      refine ⟨finalSt, rfl, hValid, hAdj, hCap, ?_, hPre⟩
      intro s hs
      have hH := hHashes s hs
      have ⟨hM, hT, hP, hE, hA⟩ := hStepProps s hs
      have ⟨hAmt, hHum⟩ := hSpendSteps s hs
      exact ⟨hH, hM, hT, hP, hE, hA, hAmt, hHum⟩

end IdemcoreVerifier.ZkAgent
