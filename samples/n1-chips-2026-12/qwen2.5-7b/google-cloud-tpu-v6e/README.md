# Qwen2.5-7B-Instruct (N1) on Google Cloud TPU v6e

Per-position format v2 logs (digests only) of the three-prompt test set A. Every log in this folder is checked position by position against the x86-64 reference logs in [../x86-64-host-reference](../x86-64-host-reference) (`idemcore-verify samples` re-checks this; the pairs are listed in [../../../PAIRS.tsv](../../../PAIRS.tsv)).

Measured 2026-12-15. Bit-identical to the pinned reference; no speed is claimed.
