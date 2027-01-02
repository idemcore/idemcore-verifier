/-
Idemcore Peak #20 — Post-Quantum Hybrid Receipt Signatures & JCS Validation Invariants.

Formalizes the verification contract for post-quantum receipt profiles:
  1. Strict algorithm pinning and downgrade prevention (classical R1 cannot satisfy PQ profiles)
  2. Pairwise distinct domain separation tags across all four signature profiles
  3. Exact public key and signature byte-length pinning (NIST FIPS 204 ML-DSA-65,
     NIST FIPS 205 SLH-DSA-SHA2-128s, and Hybrid Ed25519 + ML-DSA-65)
  4. Conjunction requirement for Hybrid Ed25519 + ML-DSA-65 (both signatures MUST verify)
  5. Strict JCS canonical preimage validation (no unpaired UTF-16 surrogates,
     recursive whole-number range checks, canonical profile label binding)

Zero sorry. Strictly standard Lean 4 axioms.
-/

namespace IdemcoreVerifier.PqReceipt

/-- Supported receipt signature profiles (classical R1 + three R7 PQ profiles). -/
inductive SigProfile where
  | classicalR1
  | hybridEd25519MlDsa65
  | pureMlDsa65
  | pureSlhDsaSha2128s
  deriving DecidableEq, Repr

/-- Exact domain separator string for each profile. -/
def domainTag : SigProfile → String
  | .classicalR1          => "idemcore-receipt/r1\n"
  | .hybridEd25519MlDsa65 => "idemcore-receipt/r7-pq/ed25519+ml-dsa-65\n"
  | .pureMlDsa65          => "idemcore-receipt/r7-pq/ml-dsa-65\n"
  | .pureSlhDsaSha2128s   => "idemcore-receipt/r7-pq/slh-dsa-sha2-128s\n"

/-- Exact public key length in bytes for each profile. -/
def expectedPkBytes : SigProfile → Nat
  | .classicalR1          => 32
  | .hybridEd25519MlDsa65 => 32 + 1952
  | .pureMlDsa65          => 1952
  | .pureSlhDsaSha2128s   => 32

/-- Exact signature length in bytes for each profile. -/
def expectedSigBytes : SigProfile → Nat
  | .classicalR1          => 64
  | .hybridEd25519MlDsa65 => 64 + 3309
  | .pureMlDsa65          => 3309
  | .pureSlhDsaSha2128s   => 7856

/-- Whether a profile provides post-quantum signature security. -/
def isPostQuantum : SigProfile → Bool
  | .classicalR1          => false
  | .hybridEd25519MlDsa65 => true
  | .pureMlDsa65          => true
  | .pureSlhDsaSha2128s   => true

/-- Abstract verified JCS canonical preimage state. -/
structure JcsState where
  validUtf8          : Bool
  noUnpairedSurrogate : Bool
  wholeNumberInRange : Bool
  canonicalKeyOrder  : Bool
  profileLabelMatch  : Bool
  deriving DecidableEq, Repr

/-- Strict JCS validation predicate matching receipt canonicalization rules. -/
def jcsValid (j : JcsState) : Prop :=
  j.validUtf8 = true ∧
  j.noUnpairedSurrogate = true ∧
  j.wholeNumberInRange = true ∧
  j.canonicalKeyOrder = true ∧
  j.profileLabelMatch = true

/-- Abstract Post-Quantum receipt verification envelope. -/
structure PqEnvelope where
  claimedProfile   : SigProfile
  domainPresented  : String
  pkBytes          : Nat
  sigBytes         : Nat
  ed25519Valid     : Bool
  pqSigValid       : Bool
  jcs              : JcsState
  deriving DecidableEq, Repr

/-- Caller-pinned policy for PQ receipt verification. -/
structure PqPolicy where
  requiredProfile  : SigProfile
  requirePq        : Bool
  deriving DecidableEq, Repr

/-- Cryptographic signature predicate per profile (hybrid requires BOTH). -/
def sigValidForProfile (env : PqEnvelope) : Prop :=
  match env.claimedProfile with
  | .classicalR1          => env.ed25519Valid = true
  | .hybridEd25519MlDsa65 => env.ed25519Valid = true ∧ env.pqSigValid = true
  | .pureMlDsa65          => env.pqSigValid = true
  | .pureSlhDsaSha2128s   => env.pqSigValid = true

/-- Complete PQ receipt verification predicate. -/
def VerifyPqReceipt (env : PqEnvelope) (pol : PqPolicy) : Prop :=
  env.claimedProfile = pol.requiredProfile ∧
  (pol.requirePq = true → isPostQuantum env.claimedProfile = true) ∧
  env.domainPresented = domainTag env.claimedProfile ∧
  env.pkBytes = expectedPkBytes env.claimedProfile ∧
  env.sigBytes = expectedSigBytes env.claimedProfile ∧
  sigValidForProfile env ∧
  jcsValid env.jcs

/-- Theorem 1: Domain separation tags are injective across all signature profiles. -/
theorem domain_tag_injective (p1 p2 : SigProfile)
    (h : domainTag p1 = domainTag p2) : p1 = p2 := by
  cases p1 <;> cases p2 <;> simp [domainTag] at h ⊢

/-- Theorem 2: Classical R1 is strictly rejected when a PQ policy requires post-quantum security. -/
theorem rejects_classical_downgrade (env : PqEnvelope) (pol : PqPolicy)
    (hReq : pol.requirePq = true)
    (hClass : env.claimedProfile = .classicalR1) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, hPq, _, _, _, _, _⟩
  have h := hPq hReq
  rw [hClass] at h
  simp [isPostQuantum] at h

/-- Theorem 3: Algorithm mismatch between receipt and caller policy is rejected. -/
theorem rejects_alg_mismatch (env : PqEnvelope) (pol : PqPolicy)
    (hne : env.claimedProfile ≠ pol.requiredProfile) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨heq, _⟩
  exact hne heq

/-- Theorem 4: Cross-profile domain separator replay is rejected. -/
theorem rejects_cross_domain_replay (env : PqEnvelope) (pol : PqPolicy) (other : SigProfile)
    (hne : other ≠ env.claimedProfile)
    (hdom : env.domainPresented = domainTag other) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, htag, _, _, _, _⟩
  rw [hdom] at htag
  exact hne (domain_tag_injective other env.claimedProfile htag)

/-- Theorem 5: Public key byte-length mismatch is rejected. -/
theorem rejects_pk_length_mismatch (env : PqEnvelope) (pol : PqPolicy)
    (hbad : env.pkBytes ≠ expectedPkBytes env.claimedProfile) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, hpk, _, _, _⟩
  exact hbad hpk

/-- Theorem 6: Signature byte-length mismatch is rejected. -/
theorem rejects_sig_length_mismatch (env : PqEnvelope) (pol : PqPolicy)
    (hbad : env.sigBytes ≠ expectedSigBytes env.claimedProfile) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, hsig, _, _⟩
  exact hbad hsig

/-- Theorem 7: Hybrid Ed25519+ML-DSA-65 rejects if Ed25519 signature fails (even if ML-DSA-65 passes). -/
theorem hybrid_rejects_bad_ed25519 (env : PqEnvelope) (pol : PqPolicy)
    (hprof : env.claimedProfile = .hybridEd25519MlDsa65)
    (hbad : env.ed25519Valid = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, hsig, _⟩
  rw [sigValidForProfile, hprof] at hsig
  rcases hsig with ⟨hed, _⟩
  rw [hbad] at hed
  exact Bool.false_ne_true hed

/-- Theorem 8: Hybrid Ed25519+ML-DSA-65 rejects if ML-DSA-65 signature fails (even if Ed25519 passes). -/
theorem hybrid_rejects_bad_mldsa65 (env : PqEnvelope) (pol : PqPolicy)
    (hprof : env.claimedProfile = .hybridEd25519MlDsa65)
    (hbad : env.pqSigValid = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, hsig, _⟩
  rw [sigValidForProfile, hprof] at hsig
  rcases hsig with ⟨_, hpq⟩
  rw [hbad] at hpq
  exact Bool.false_ne_true hpq

/-- Theorem 9: Pure ML-DSA-65 rejects when PQ signature verification fails. -/
theorem pure_mldsa65_rejects_bad_sig (env : PqEnvelope) (pol : PqPolicy)
    (hprof : env.claimedProfile = .pureMlDsa65)
    (hbad : env.pqSigValid = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, hsig, _⟩
  rw [sigValidForProfile, hprof] at hsig
  rw [hbad] at hsig
  exact Bool.false_ne_true hsig

/-- Theorem 10: Pure SLH-DSA-SHA2-128s rejects when PQ signature verification fails. -/
theorem pure_slhdsa_rejects_bad_sig (env : PqEnvelope) (pol : PqPolicy)
    (hprof : env.claimedProfile = .pureSlhDsaSha2128s)
    (hbad : env.pqSigValid = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, hsig, _⟩
  rw [sigValidForProfile, hprof] at hsig
  rw [hbad] at hsig
  exact Bool.false_ne_true hsig

/-- Theorem 11: Unpaired UTF-16 surrogate in JCS preimage is rejected. -/
theorem rejects_unpaired_surrogate (env : PqEnvelope) (pol : PqPolicy)
    (hbad : env.jcs.noUnpairedSurrogate = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, _, ⟨_, hsurr, _, _, _⟩⟩
  rw [hbad] at hsurr
  exact Bool.false_ne_true hsurr

/-- Theorem 12: Out-of-range whole number in committed JSON is rejected. -/
theorem rejects_out_of_range_whole_number (env : PqEnvelope) (pol : PqPolicy)
    (hbad : env.jcs.wholeNumberInRange = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, _, ⟨_, _, hrng, _, _⟩⟩
  rw [hbad] at hrng
  exact Bool.false_ne_true hrng

/-- Theorem 13: Non-canonical UTF-16 key ordering is rejected. -/
theorem rejects_noncanonical_key_order (env : PqEnvelope) (pol : PqPolicy)
    (hbad : env.jcs.canonicalKeyOrder = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, _, ⟨_, _, _, hord, _⟩⟩
  rw [hbad] at hord
  exact Bool.false_ne_true hord

/-- Theorem 14: Canonical profile label mismatch is rejected. -/
theorem rejects_profile_label_mismatch (env : PqEnvelope) (pol : PqPolicy)
    (hbad : env.jcs.profileLabelMatch = false) :
    ¬ VerifyPqReceipt env pol := by
  intro ⟨_, _, _, _, _, _, ⟨_, _, _, _, hlbl⟩⟩
  rw [hbad] at hlbl
  exact Bool.false_ne_true hlbl

/-- Theorem 15: Hybrid Ed25519+ML-DSA-65 exact sizes (PK = 1984 B, Sig = 3373 B). -/
theorem hybrid_exact_sizes :
    expectedPkBytes .hybridEd25519MlDsa65 = 1984 ∧
    expectedSigBytes .hybridEd25519MlDsa65 = 3373 := by
  constructor <;> rfl

/-- Theorem 16: Honest completeness for Hybrid Ed25519+ML-DSA-65. -/
theorem hybrid_honest_completeness :
    VerifyPqReceipt
      { claimedProfile  := .hybridEd25519MlDsa65
        domainPresented := domainTag .hybridEd25519MlDsa65
        pkBytes         := 1984
        sigBytes        := 3373
        ed25519Valid    := true
        pqSigValid      := true
        jcs             := { validUtf8 := true, noUnpairedSurrogate := true,
                             wholeNumberInRange := true, canonicalKeyOrder := true,
                             profileLabelMatch := true } }
      { requiredProfile := .hybridEd25519MlDsa65
        requirePq       := true } := by
  refine ⟨rfl, ?_, rfl, rfl, rfl, ⟨rfl, rfl⟩, ⟨rfl, rfl, rfl, rfl, rfl⟩⟩
  intro _
  rfl

end IdemcoreVerifier.PqReceipt
