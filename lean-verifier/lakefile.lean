import Lake
open Lake DSL

package «idemcore-verifier» where
  leanOptions := #[
    ⟨`autoImplicit, false⟩
  ]

@[default_target]
lean_lib «IdemcoreVerifier» where
  roots := #[`IdemcoreVerifier]
