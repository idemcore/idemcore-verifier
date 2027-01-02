# Idemcore Lean 4 Formal Verifier — Theorem-to-Property Map (v5.0.0)

All **207 theorems** across **15 Lean 4 modules** build cleanly with `lake build`, **`0 sorry`**, and depend strictly on standard Lean axioms (`propext` and `Quot.sound`; zero custom axioms).

## Summary by Module

| Module | Peak / Layer | Theorems | Formalized Scope & Security Property |
|---|---|---:|---|
| `Invariants.lean` | Layer 4 (Peaks #1–#5) | 13 | Soundness floor, weight-root pinning, and cross-silicon replay invariants |
| `Policy.lean` | Core | 0 | Caller-pinned policy validation and soundness floor checks |
| `Types.lean` | Core | 0 | Canonical receipt, policy, and hash-oracle types |
| `ZkAgent.lean` | Layer 5 (ZK-Agent) | 8 | ZAGT v1 / ZAGP v1 trajectory chain, policy gating, and refusal invariants |
| `ZkCompliance.lean` | Layer 2 (Peak #7 Compliance) | 22 | IDEMZUNC v1/v2 / IDEMZUNP v1/v2 non-membership & unlearning (28/28L self_attn.o_proj 2048x2048 + LoRA rank-32) |
| `ZkDistributed.lean` | Layer 4 (Peak #14 Distributed) | 19 | ZDIST v1 / ZDSP v1 heterogeneous 3-GPU pipeline-sharded invariants (full model, 36/36L, 687/687 tensors) |
| `ZkDualBlind.lean` | Layer 4 (Peak #13 DualBlind v1) | 24 | ZDBW v1 / ZDBP v1 dual-blind zero-weight-leak & zero-I/O-leak invariants (full model, 310/310 tensors, T=1) |
| `ZkDualBlindV2.lean` | Layer 4 (Peak #16 DualBlind v2) | 16 | ZDBW v2 / ZDBP v2 multi-token folded dual-blind invariants (full model, 310/310 tensors, T=64..512) |
| `ZkKvCacheO1.lean` | Layer 4 (Peak #10 KV-Cache) | 20 | IDEMZKV1 v2 / IDEMZKVP v2 O(1) KV-cache continuity (full model, 310/310 tensors) |
| `ZkMultimodal.lean` | Layer 6 (Peak #8 VLM) | 19 | ZMUL v3 / ZMUP v3 27/27 ViT + 48/48 MoE vision-language chain invariants |
| `ZkPot.lean` | Layer 2 (Peak #7 PoT) | 4 | IDEMZPOT / IDEMZPOP verifiable LoRA training step invariants |
| `ZkPrivateWeights.lean` | Layer 4 (Peak #11 PrivateWeights) | 27 | ZPRW v4 / ZPRP v4 zero-weight-leak full-model invariants (310/310 tensors) |
| `ZkRecursive.lean` | Layer 4 (Peak #6 IVC) | 12 | IDEMZREC / IDEMZREP constant-size recursive IVC folding invariants |
| `ZkRlGrpo.lean` | Layer 2 (Peak #15 ZK-RL/GRPO) | 16 | ZRLG v1 / IDEMZRLP v1 verifiable GRPO reward, advantage, ratio clipping, and proximal KL update (28/28L self_attn.o_proj 2048x2048 + LoRA rank-32, G=4) |
| `ZkVideoControl.lean` | Layer 6 (Peak #12 Video+Control) | 7 | ZMVC v1 / ZMVP v1 4-frame temporal chain and 6 physical-AI safety gates |
| **Total** | **All 16 Peaks** | **207** | **0 sorry · standard axioms only (`propext`, `Quot.sound`)** |

## Complete Theorem Index

### `Invariants.lean` (13 theorems — Layer 4 (Peaks #1–#5))

1. `verifyPinned_valid_iff_parts`
2. `checkPolicy_true_implies`
3. `n3_n12a_model_root_pinning`
4. `n12b_no_soundness_downgrade`
5. `v2_johnson_100bit_soundness`
6. `n12cd_prompt_and_output_binding`
7. `arch_pinning`
8. `n11b_prefill_empty_kv_root`
9. `n11c_kv_chain_head_continuity`
10. `n1_n10_crypto_failure_rejected`
11. `policy_mismatch_returns_code`
12. `v3_zero_leak_soundness_and_pinning`
13. `v3_johnson_128bit_soundness`

### `ZkAgent.lean` (8 theorems — Layer 5 (ZK-Agent))

1. `stepOk_implies`
2. `zk_agent_trajectory_hash_chain_binding`
3. `zk_agent_spend_cap_and_human_approval_invariant`
4. `stateBackedByPrefix_advance`
5. `zk_agent_wire_prerequisite_aux`
6. `zk_agent_wire_transfer_prerequisite_invariant`
7. `verifySteps_all_step_props`
8. `zk_agent_trajectory_soundness_and_policy_invariance`

### `ZkCompliance.lean` (22 theorems — Layer 2 (Peak #7 Compliance))

1. `sorted_sandwich_excludes_target`
2. `sorted_non_membership_soundness`
3. `in_corpus_doc_cannot_have_non_membership`
4. `non_adjacent_leaves_rejected`
5. `broken_pointer_rejected`
6. `unsorted_neighbors_rejected`
7. `invalid_neighbor_inclusion_rejected`
8. `checkAllNonMemberships_forall`
9. `policy_mismatch_sorted_root`
10. `swapped_dataset_root_rejected`
11. `soundness_downgrade_rejected`
12. `broken_corpus_binding_rejected`
13. `compliance_accept_implies_zpot_and_non_membership`
14. `fake_unlearning_same_weights_rejected`
15. `stale_checkpoint_replay_rejected`
16. `undeleted_record_rejected`
17. `broken_neighbor_stitching_rejected`
18. `gdpr_unlearning_completeness`
19. `multilayer_layer_count_pinned`
20. `single_layer_tamper_rejected`
21. `multilayer_weight_chain_break_rejected`
22. `multilayer_28l_gdpr_unlearning_completeness`

### `ZkDistributed.lean` (19 theorems — Layer 4 (Peak #14 Distributed))

1. `profile_101bit_meets_johnson_floor`
2. `profile_128bit_meets_johnson_floor`
3. `legacy_v0_rejected`
4. `wrong_shard_count_rejected`
5. `soundness_downgrade_rejected`
6. `johnson_floor_enforced`
7. `model_root_mismatch_rejected`
8. `cross_prompt_replay_rejected`
9. `swapped_first_shard_id_rejected`
10. `nonzero_start_layer_rejected`
11. `dropped_layer_gap_between_s0_s1_rejected`
12. `corrupted_boundary_root_s0_s1_rejected`
13. `corrupted_boundary_norm_s0_s1_rejected`
14. `corrupted_embed_in_root_rejected`
15. `invalid_shard_pcs_rejected`
16. `invalid_shard_residual_rejected`
17. `distributed_weight_manifest_uniqueness`
18. `heterogeneous_parity_chain_uniqueness`
19. `three_shard_36l_full_depth_coverage`

### `ZkDualBlind.lean` (24 theorems — Layer 4 (Peak #13 DualBlind v1))

1. `zdbw_format_version_enforced`
2. `zdbw_wrong_version_rejected`
3. `zdbw_weight_root_binding`
4. `zdbw_weight_tamper_rejected`
5. `zdbw_request_id_binding`
6. `zdbw_prompt_commitment_binding`
7. `zdbw_prompt_substitution_rejected`
8. `zdbw_output_commitment_binding`
9. `zdbw_output_substitution_rejected`
10. `zdbw_anti_downgrade_architecture`
11. `zdbw_layer_truncation_rejected`
12. `zdbw_vocab_truncation_rejected`
13. `zdbw_soundness_floor`
14. `zdbw_101bit_profile_exceeds_floor`
15. `zdbw_128bit_profile_exceeds_floor`
16. `zdbw_all_subproofs_verified`
17. `zdbw_invalid_onehot_rejected`
18. `zdbw_invalid_argmax_rejected`
19. `zdbw_onehot_boolean_sum_implies_le_one`
20. `zdbw_three_limb_gap_nonneg`
21. `zdbw_argmax_optimality`
22. `zdbw_argmax_exact_selection`
23. `zdbw_dual_blind_no_cleartext`
24. `zdbw_cross_silicon_zero_bit_parity`

### `ZkDualBlindV2.lean` (16 theorems — Layer 4 (Peak #16 DualBlind v2))

1. `v2_rejects_query_downgrade`
2. `v2_rejects_pow_downgrade`
3. `v2_rejects_wrong_format_version`
4. `v2_rejects_altered_num_tokens`
5. `v2_rejects_weight_substitution`
6. `v2_rejects_prompt_substitution`
7. `v2_rejects_seq_io_mismatch`
8. `v2_rejects_output_substitution`
9. `v2_single_token_io_tamper_detected`
10. `v2_single_token_diff_rejects`
11. `v2_honest_batch_zero_folded_residual`
12. `v2_single_token_error_nonzero_fold`
13. `v2_zero_leak_implies_dual_privacy`
14. `v2_amortized_receipt_le_total`
15. `v2_cross_silicon_determinism`
16. `v2_accepted_has_exact_t_roots`

### `ZkKvCacheO1.lean` (20 theorems — Layer 4 (Peak #10 KV-Cache))

1. `kv_o1_constant_frame_size`
2. `kv_o1_101bit_exact_size_16_64_128`
3. `kv_o1_128bit_exact_size_16_64_128`
4. `kv_o1_non_truncation`
5. `kv_o1_min_chain_length`
6. `kv_o1_step_kv_injective`
7. `kv_o1_step_token_binding`
8. `kv_o1_anti_rollback`
9. `kv_o1_anti_replay`
10. `kv_o1_token_swap_rejected`
11. `kv_o1_model_root_binding`
12. `kv_o1_101bit_cannot_satisfy_128bit`
13. `kv_o1_zero_leak_enforced`
14. `kv_o1_padding_integrity`
15. `kv_o1_ivc_fold_counts`
16. `kv_o1_chain_deterministic`
17. `kv_o1_decider_soundness`
18. `kv_o1_end_to_end_soundness`
19. `zkv2_non_circular_policy_output_binding`
20. `zkv2_output_tamper_rejected`

### `ZkMultimodal.lean` (19 theorems — Layer 6 (Peak #8 VLM))

1. `policy_root_pinned`
2. `c2pa_origin_attestation_sound`
3. `anti_frame_substitution_binding`
4. `sensor_freshness_window_enforced`
5. `stale_sensor_replay_rejected`
6. `zero_raw_pixel_egress_enforced`
7. `physical_actuator_envelope_enforced`
8. `clearance_margin_enforced`
9. `confidence_gate_enforced`
10. `high_criticality_requires_human_cosig`
11. `missing_human_cosig_rejected`
12. `out_of_envelope_torque_rejected`
13. `vlm_zk_execution_soundness_floor`
14. `zk_multimodal_end_to_end_soundness_and_safety_invariance`
15. `verifyAllVitBlocks_forall`
16. `vit27_full_block_coverage_and_moe_chaining`
17. `vit27_single_block_tamper_rejected`
18. `vit27_block_count_downgrade_rejected`
19. `zk_multimodal_vit27_zero_gap_master`

### `ZkPot.lean` (4 theorems — Layer 2 (Peak #7 PoT))

1. `zkpot_dataset_provenance_invariant`
2. `zkpot_weight_and_opt_chain_continuity`
3. `zkpot_101bit_johnson_soundness`
4. `zkpot_128bit_johnson_soundness`

### `ZkPrivateWeights.lean` (27 theorems — Layer 4 (Peak #11 PrivateWeights))

1. `profile_101bit_meets_johnson_floor`
2. `profile_128bit_meets_johnson_floor`
3. `legacy_v1_rejected`
4. `legacy_v2_rejected`
5. `legacy_v3_rejected`
6. `anti_downgrade_architecture_binding`
7. `truncated_layer_downgrade_rejected`
8. `smaller_sibling_dim_downgrade_rejected`
9. `mlp_width_downgrade_rejected`
10. `lm_head_vocab_downgrade_rejected`
11. `gqa_head_downgrade_rejected`
12. `cross_prompt_replay_rejected`
13. `cross_request_replay_rejected`
14. `prompt_token_swap_rejected`
15. `soundness_floor_enforced`
16. `rope_or_attention_tamper_rejected`
17. `embed_or_lm_head_tamper_rejected`
18. `full_310_tensor_anti_downgrade_soundness`
19. `norm_tensor_1ulp_tamper_rejected`
20. `embed_or_lm_head_1ulp_tamper_rejected`
21. `layer_2d_tensor_1ulp_tamper_rejected`
22. `provider_salt_uniqueness`
23. `zero_weight_leak_binding`
24. `silu_logup_tamper_rejected`
25. `silu_quant_tamper_rejected`
26. `rmsnorm_exact_tamper_rejected`
27. `attn_scale_tamper_rejected`

### `ZkRecursive.lean` (12 theorems — Layer 4 (Peak #6 IVC))

1. `r1_verify_valid_iff`
2. `r2_bilinear_pointwise_identity`
3. `r3_accepted_enforces_bilinear_fold`
4. `r4_policy_and_model_root_pinning`
5. `r5_topology_and_boundary_binding`
6. `r6_count_conservation`
7. `r7_multigpu_balanced_partition`
8. `r8_sequential_ivc_step_continuity`
9. `r9_o1_verifier_work_invariance`
10. `r10_proven_johnson_profiles`
11. `r11_zero_leak_enforcement`
12. `r12_crypto_fail_closed`

### `ZkRlGrpo.lean` (16 theorems — Layer 2 (Peak #15 ZK-RL/GRPO))

1. `grpo_full_28_layers`
2. `grpo_min_group_size`
3. `grpo_rejects_skipped_kl`
4. `grpo_kl_beta_soundness`
5. `grpo_rejects_reward_hacking`
6. `grpo_rejects_altered_advantage`
7. `grpo_clipped_ratio_bounded`
8. `grpo_rejects_clipping_bypass`
9. `grpo_rejects_zero_std`
10. `grpo_std_exact_isqrt`
11. `grpo_enforces_weight_update`
12. `grpo_rejects_tampered_w1_root`
13. `grpo_rejects_tampered_w0_root`
14. `grpo_proximal_kl_unique`
15. `grpo_soundness_policy_floor`
16. `grpo_requires_pcs_valid`

### `ZkVideoControl.lean` (7 theorems — Layer 6 (Peak #12 Video+Control))

1. `video_frame_drop_impossible`
2. `video_temporal_swap_rejected`
3. `video_timestamp_rollback_rejected`
4. `video_zero_pixel_leak_all_frames`
5. `video_control_safety_gates_binding`
6. `video_single_frame_single_vit_block_tamper_rejected`
7. `zk_video_control_master_soundness`
