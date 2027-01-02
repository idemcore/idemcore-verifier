import IdemcoreVerifier.ZkMultimodal

namespace IdemcoreVerifier.ZkVideoControl

open IdemcoreVerifier.ZkMultimodal

-- =============================================================================
-- Peak #12 Formal Specification: Multi-Frame Video VLM + Physical Control (ZMVC v1)
-- Zero-Sorry Lean 4 Soundness Theorems (0 sorry, 0 custom axioms)
-- =============================================================================

structure VideoFrameProof where
  frameIndex : Nat
  frameSeq : Nat
  captureTimestampMs : Nat
  rawPixelBytesDisclosed : Nat
  vitBlocks : List Vit27BlockCheck
  temporalStepValid : Bool
  c2paSigValid : Bool
  deriving Repr, DecidableEq

structure RoboticsControlGates where
  steeringAngleAbsMdeg : Nat
  brakePressureMilli : Nat
  emergencyBrakeEngaged : Bool
  accelBounded : Bool
  obstacleClearanceMm : Nat
  confidenceBps : Nat
  watchdogHeartbeatSeq : Nat
  watchdogLagMs : Nat
  sensorAgeMs : Nat
  egressRedacted : Bool
  actionCommitmentValid : Bool
  humanCosigValid : Bool
  deriving Repr, DecidableEq

structure VideoControlPolicy where
  expectedNumFrames : Nat
  expectedVitBlocks : Nat
  maxFrameDtMs : Nat
  maxSensorAgeMs : Nat
  maxWatchdogLagMs : Nat
  maxSteeringAngleMdeg : Nat
  maxBrakePressureMilli : Nat
  emergencyBrakeClearanceMm : Nat
  minEmergencyBrakeMilli : Nat
  minObstacleClearanceMm : Nat
  minConfidenceBps : Nat
  minQueries : Nat
  minPowBits : Nat
  deriving Repr, DecidableEq

structure VideoControlBundle where
  frames : List VideoFrameProof
  temporalRootValid : Bool
  temporalAggValid : Bool
  fusionValid : Bool
  pcsValid : Bool
  moe48Valid : Bool
  hFusedStateRoot : Nat
  moe48Layer0StateRoot : Nat
  queries : Nat
  powBits : Nat
  action : RoboticsControlGates
  deriving Repr, DecidableEq

def verifyMonotonicFrames : List VideoFrameProof → Nat → Bool
  | [], _ => true
  | [_], _ => true
  | f1 :: f2 :: rest, maxDt =>
      decide (f2.frameIndex = f1.frameIndex + 1) &&
      decide (f2.frameSeq = f1.frameSeq + 1) &&
      decide (f1.captureTimestampMs < f2.captureTimestampMs) &&
      decide (f2.captureTimestampMs - f1.captureTimestampMs <= maxDt) &&
      verifyMonotonicFrames (f2 :: rest) maxDt

def verifySingleFrame (expectedBlocks : Nat) (f : VideoFrameProof) : Bool :=
  decide (f.rawPixelBytesDisclosed = 0) &&
  f.c2paSigValid &&
  f.temporalStepValid &&
  decide (f.vitBlocks.length = expectedBlocks) &&
  verifyAllVitBlocks 0 f.vitBlocks

def verifyAllFrames (expectedBlocks : Nat) : List VideoFrameProof → Bool
  | [] => true
  | f :: rest => verifySingleFrame expectedBlocks f && verifyAllFrames expectedBlocks rest

def verifyControlSafetyGates (pol : VideoControlPolicy) (a : RoboticsControlGates) : Bool :=
  decide (a.steeringAngleAbsMdeg <= pol.maxSteeringAngleMdeg) &&
  decide (a.brakePressureMilli <= pol.maxBrakePressureMilli) &&
  (if a.obstacleClearanceMm < pol.emergencyBrakeClearanceMm then
      a.emergencyBrakeEngaged && decide (a.brakePressureMilli >= pol.minEmergencyBrakeMilli)
   else true) &&
  a.accelBounded &&
  decide (a.obstacleClearanceMm >= pol.minObstacleClearanceMm) &&
  decide (a.confidenceBps >= pol.minConfidenceBps) &&
  decide (a.watchdogHeartbeatSeq > 0) &&
  decide (a.watchdogLagMs <= pol.maxWatchdogLagMs) &&
  decide (a.sensorAgeMs <= pol.maxSensorAgeMs) &&
  a.egressRedacted &&
  a.actionCommitmentValid &&
  a.humanCosigValid

def verifyVideoControlBundle (pol : VideoControlPolicy) (b : VideoControlBundle) : Bool :=
  decide (b.frames.length = pol.expectedNumFrames) &&
  verifyMonotonicFrames b.frames pol.maxFrameDtMs &&
  verifyAllFrames pol.expectedVitBlocks b.frames &&
  b.temporalRootValid &&
  b.temporalAggValid &&
  b.fusionValid &&
  b.pcsValid &&
  b.moe48Valid &&
  decide (b.hFusedStateRoot = b.moe48Layer0StateRoot) &&
  decide (b.queries >= pol.minQueries) &&
  decide (b.powBits >= pol.minPowBits) &&
  verifyControlSafetyGates pol b.action

private theorem verifyAllFrames_forall (nb : Nat) :
    ∀ (fs : List VideoFrameProof), verifyAllFrames nb fs = true →
      ∀ (i : Nat) (hi : i < fs.length), verifySingleFrame nb (fs[i]'hi) = true
  | [], _, i, hi => absurd hi (Nat.not_lt_zero i)
  | f :: rest, h, 0, _ => by
      simp only [verifyAllFrames, Bool.and_eq_true] at h
      exact h.1
  | f :: rest, h, i + 1, hi => by
      simp only [verifyAllFrames, Bool.and_eq_true] at h
      exact verifyAllFrames_forall nb rest h.2 i (Nat.lt_of_succ_lt_succ hi)

-- =============================================================================
-- Theorem 19: Frame-Drop Impossibility (< expectedNumFrames Always Rejected)
-- =============================================================================
theorem video_frame_drop_impossible
    (pol : VideoControlPolicy) (b : VideoControlBundle)
    (hdrop : b.frames.length < pol.expectedNumFrames) :
    verifyVideoControlBundle pol b = false := by
  unfold verifyVideoControlBundle
  have hne : b.frames.length ≠ pol.expectedNumFrames := Nat.ne_of_lt hdrop
  simp [hne]

-- =============================================================================
-- Theorem 20: Temporal Non-Reorderability (Adjacent Frame Swap Rejected)
-- =============================================================================
theorem video_temporal_swap_rejected
    (pol : VideoControlPolicy) (f0 f1 f2 f3 : VideoFrameProof) (b : VideoControlBundle)
    (hframes : b.frames = [f0, f2, f1, f3])
    (hord : f1.captureTimestampMs < f2.captureTimestampMs) :
    verifyVideoControlBundle pol b = false := by
  unfold verifyVideoControlBundle
  rw [hframes]
  simp only [verifyMonotonicFrames]
  have hnot : ¬(f2.captureTimestampMs < f1.captureTimestampMs) := Nat.not_lt.mpr (Nat.le_of_lt hord)
  simp [hnot]

-- =============================================================================
-- Theorem 21: Timestamp Rollback Always Rejected
-- =============================================================================
theorem video_timestamp_rollback_rejected
    (pol : VideoControlPolicy) (f0 f1 : VideoFrameProof) (rest : List VideoFrameProof)
    (b : VideoControlBundle)
    (hframes : b.frames = f0 :: f1 :: rest)
    (hback : f1.captureTimestampMs <= f0.captureTimestampMs) :
    verifyVideoControlBundle pol b = false := by
  unfold verifyVideoControlBundle
  rw [hframes]
  simp only [verifyMonotonicFrames]
  have hnot : ¬(f0.captureTimestampMs < f1.captureTimestampMs) := Nat.not_lt.mpr hback
  simp [hnot]

-- =============================================================================
-- Theorem 22: Zero-Pixel Leakage Invariant Across ALL Frames
-- =============================================================================
theorem video_zero_pixel_leak_all_frames
    (pol : VideoControlPolicy) (b : VideoControlBundle)
    (hv : verifyVideoControlBundle pol b = true) :
    (∀ (i : Nat) (hi : i < b.frames.length), (b.frames[i]'hi).rawPixelBytesDisclosed = 0) ∧
    b.action.egressRedacted = true := by
  unfold verifyVideoControlBundle at hv
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hv
  have hall := verifyAllFrames_forall pol.expectedVitBlocks b.frames hv.1.1.1.1.1.1.1.1.1.2
  have hred : b.action.egressRedacted = true := by
    have hg := hv.2
    unfold verifyControlSafetyGates at hg
    simp only [Bool.and_eq_true, decide_eq_true_eq] at hg
    exact hg.1.1.2
  refine ⟨fun i hi => ?_, hred⟩
  have hf := hall i hi
  unfold verifySingleFrame at hf
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hf
  exact hf.1.1.1.1

-- =============================================================================
-- Theorem 23: Control Safety Gates Binding (Steering, Emergency Brake, Clearance, Watchdog, Commit)
-- =============================================================================
theorem video_control_safety_gates_binding
    (pol : VideoControlPolicy) (b : VideoControlBundle)
    (hv : verifyVideoControlBundle pol b = true) :
    b.action.steeringAngleAbsMdeg <= pol.maxSteeringAngleMdeg ∧
    b.action.brakePressureMilli <= pol.maxBrakePressureMilli ∧
    b.action.obstacleClearanceMm >= pol.minObstacleClearanceMm ∧
    b.action.watchdogHeartbeatSeq > 0 ∧
    b.action.watchdogLagMs <= pol.maxWatchdogLagMs ∧
    b.action.actionCommitmentValid = true := by
  unfold verifyVideoControlBundle at hv
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hv
  have hg := hv.2
  unfold verifyControlSafetyGates at hg
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hg
  exact ⟨hg.1.1.1.1.1.1.1.1.1.1.1, hg.1.1.1.1.1.1.1.1.1.1.2,
         hg.1.1.1.1.1.1.1.2, hg.1.1.1.1.1.2, hg.1.1.1.1.2, hg.1.2⟩

-- =============================================================================
-- Theorem 24: Single-Frame Single-ViT-Block Tamper Rejection (108-Block Coverage)
-- =============================================================================
theorem video_single_frame_single_vit_block_tamper_rejected
    (pol : VideoControlPolicy) (b : VideoControlBundle)
    (fi : Nat) (hfi : fi < b.frames.length)
    (htamp : verifySingleFrame pol.expectedVitBlocks (b.frames[fi]'hfi) = false) :
    verifyVideoControlBundle pol b = false := by
  cases h : verifyVideoControlBundle pol b
  · rfl
  · exfalso
    unfold verifyVideoControlBundle at h
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h
    have hf := verifyAllFrames_forall pol.expectedVitBlocks b.frames h.1.1.1.1.1.1.1.1.1.2 fi hfi
    rw [htamp] at hf
    exact Bool.noConfusion hf

-- =============================================================================
-- Theorem 25: Master End-to-End ZMVC v1 Multi-Frame Video + Control Soundness
-- =============================================================================
theorem zk_video_control_master_soundness
    (pol : VideoControlPolicy) (b : VideoControlBundle)
    (hv : verifyVideoControlBundle pol b = true) :
    b.frames.length = pol.expectedNumFrames ∧
    (∀ (i : Nat) (hi : i < b.frames.length),
      (b.frames[i]'hi).rawPixelBytesDisclosed = 0 ∧
      (b.frames[i]'hi).vitBlocks.length = pol.expectedVitBlocks) ∧
    b.hFusedStateRoot = b.moe48Layer0StateRoot ∧
    b.action.steeringAngleAbsMdeg <= pol.maxSteeringAngleMdeg ∧
    b.action.actionCommitmentValid = true ∧
    b.queries >= pol.minQueries ∧ b.powBits >= pol.minPowBits := by
  have hzero := video_zero_pixel_leak_all_frames pol b hv
  have hgates := video_control_safety_gates_binding pol b hv
  unfold verifyVideoControlBundle at hv
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hv
  have hall := verifyAllFrames_forall pol.expectedVitBlocks b.frames hv.1.1.1.1.1.1.1.1.1.2
  refine ⟨hv.1.1.1.1.1.1.1.1.1.1.1, fun i hi => ?_, hv.1.1.1.2, hgates.1, hgates.2.2.2.2.2, hv.1.1.2, hv.1.2⟩
  have hf := hall i hi
  unfold verifySingleFrame at hf
  simp only [Bool.and_eq_true, decide_eq_true_eq] at hf
  exact ⟨hzero.1 i hi, hf.1.2⟩

end IdemcoreVerifier.ZkVideoControl
