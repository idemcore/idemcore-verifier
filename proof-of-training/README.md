# Idemcore Proof-of-Training: public evidence

Public receipts and an offline checker for the report *Idemcore Proof-of-Training: Bit-Identical LLM Training across GPU Vendors, with Live Cross-Vendor Mid-Training Checkpoint Handoff* (version 1.0, 30 December 2026).

## Check the bundle

Run from the root of this repository. Python 3.9 or newer, standard library only:

```bash
git clone https://github.com/idemcore/idemcore-verifier.git
cd idemcore-verifier
python3 proof-of-training/verify_pot_receipts.py
```

Exit status 0 and `RESULT: PASS` mean that every check passed. The published bundle reports `12/12 receipts valid` and the Merkle root `92798790dbeae0055fd80f5c9e4be8a64ff8f2431936742b760f3573f0566b5b`. To check a copy stored elsewhere, pass its directory: `python3 proof-of-training/verify_pot_receipts.py /path/to/bundle`.

## Verify a Training API result

Use the default receipt response from the Training API. This response contains both the receipt and Idemcore's Ed25519 signature. Do not extract, edit or remove fields before verifying it.

Install the signature dependency, set your API key in the environment, and download the completed job:

```bash
python3 -m pip install 'cryptography>=41'

export JOB_ID="trjob_..."                 # replace with your completed training job ID
# export IDEMCORE_API_KEY="..."          # set this to your own API key

curl --fail-with-body -sS \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" \
  "https://api.idemcore.net/v1/training/jobs/$JOB_ID/receipt" \
  -o receipt.json

curl --fail-with-body -sS \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" \
  "https://api.idemcore.net/v1/training/jobs/$JOB_ID/artifact" \
  -o artifact.safetensors

python3 proof-of-training/verify_pot_receipts.py \
  --receipt receipt.json \
  --artifact artifact.safetensors
```

The artifact endpoint returns the trained adapter for LoRA and the trained model for full-parameter training. The checker verifies three things:

1. **Receipt integrity:** required fields, `receipt_sha256`, the step Merkle root and consistency between recorded digests.
2. **Issuer authenticity:** the Ed25519 signature (RFC 8032), using the public key whose `kid` in `https://api.idemcore.net/v1/keys` matches `signature.key_id`. This endpoint requires an API key; the checker reads `IDEMCORE_API_KEY` and sends it only to that endpoint.
3. **Downloaded artifact:** the SHA-256 (FIPS 180-4) of the file, read in 1 MiB chunks, equals the final digest in the receipt. In Training API receipts this digest is `runs[0].digests.adapter_sha256` for LoRA or `runs[0].digests.model_sha256` for a full model, and corresponds to the job's `output_sha256`.

### Offline verification

Save the public keys while online, then verify later without network access:

```bash
curl --fail-with-body -sS \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" \
  https://api.idemcore.net/v1/keys \
  -o keys.json

python3 proof-of-training/verify_pot_receipts.py \
  --receipt receipt.json \
  --artifact artifact.safetensors \
  --keys keys.json
```

`--keys` accepts an HTTPS URL or a local JSON file in the `/v1/keys` format (a JSON Web Key Set). Only use key sets from a source you trust.

### Raw public receipts

The raw receipt returned by `?format=public` does not include a signature. Verifying it checks integrity only, and the report marks the signature as `SKIPPED`:

```bash
curl --fail-with-body -sS \
  -H "Authorization: Bearer $IDEMCORE_API_KEY" \
  "https://api.idemcore.net/v1/training/jobs/$JOB_ID/receipt?format=public" \
  -o receipt-public.json

python3 proof-of-training/verify_pot_receipts.py \
  --receipt receipt-public.json \
  --artifact artifact.safetensors
```

If you have an older or different receipt and need an integrity-only check on the standard library alone, pass `--no-sig`. An integrity-only result does not prove who issued the receipt.

### Compare two training runs

Download the receipts for two repeated runs, or for a run using Live Cross-Vendor Mid-Training Checkpoint Handoff and an uninterrupted reference run, then compare them:

```bash
python3 proof-of-training/verify_pot_receipts.py \
  --compare receipt-a.json receipt-b.json
```

The checker first verifies each receipt, including its signature when present. It then prints a table comparing `dataset_merkle_root`, every `stepN_optimizer_state_sha256`, every `stepN_resume_state_sha256`, and the final output digest. When both receipts record `dataset_sha256`, that digest is compared too. Job IDs, dates and hardware names may differ. Add `--keys keys.json` to compare signed receipts offline.

### Command reference

| Option | Purpose |
|---|---|
| `(no options)` | Verify the bundled Zenodo evidence, offline, with the standard library only. |
| `--receipt PATH` | Verify one Training API receipt: the wrapped default response or the raw `?format=public` receipt. |
| `--artifact PATH` | With `--receipt`, check a downloaded model or adapter file. |
| `--keys URL_OR_PATH` | Use this public key source. By default, signed receipts use `https://api.idemcore.net/v1/keys`. |
| `--no-sig` | Skip signature verification. The report states that authenticity was not checked. |
| `--compare A B` | Verify and compare two receipts. Accepts `--keys` or `--no-sig`. |

Exit status `0` means all requested checks passed. A failed check exits with `1`; invalid command-line usage exits with `2`.

## What is here

| Files | Tier | Workload |
|---|---|---|
| 01-02 | M1 | Deterministic LoRA, dense models (Qwen3-0.6B, Mistral-7B-v0.3) |
| 03-06 | M2 | Deterministic LoRA, MoE models |
| 07 | M3 | Full-parameter training of Qwen3-0.6B |
| 08 | M3 | Live cross-vendor mid-training checkpoint handoff |
| 09-10 | M3 | Compressed MoE QAT recovery |
| 11-12 | - | Deterministic serving |

MoE models: Qwen3-30B-A3B (30.5B total / 3.3B active) and Mistral 5 Nano (95.2B total / 6.7B active).

In receipt 08, training ran for 500 steps on an AMD Instinct MI300X, the checkpoint was transferred over the network, and an NVIDIA L40S ran steps 501-1000. The model, optimizer-state and full resume-state digests at steps 500 and 1000 equal those of uninterrupted 1000-step runs on either GPU. The run was first made on 29 December 2026 and repeated on 30 December 2026 to record the state digests. The reference comparison, the ratios and the same-device resume check in receipt 07 come from the 29 December runs.

## What the checker does

- Recomputes the SHA-256 of every receipt file and the `receipt_sha256` of every receipt.
- Recomputes `bundle_merkle_root` over all receipts.
- Recomputes every Merkle root for which leaves are published.
- Checks that runs marked `identical` carry the same digests on different chips, and that the handoff state before transfer equals the state after loading.
- Changes one byte of each receipt and confirms that the change is rejected.

## Format

- Canonical form: JSON with sorted keys, no whitespace and ASCII only. Decimal figures are strings.
- `receipt_sha256` = SHA-256 of the line `idemcore-pot-public-receipt/v1`, a newline, and the canonical receipt without that field.
- Training API signatures: Ed25519 over the canonical bytes of the complete receipt, including `receipt_sha256`, without the `idemcore-pot-public-receipt/v1` prefix. The signature is encoded as unpadded base64url (RFC 4648). Public keys are OKP JSON Web Keys (RFC 8037).
- Merkle root: leaves are the raw 32-byte digests; a parent is SHA-256 of its left and right children; an odd node at the end of a level is paired with itself.
- `joined`: SHA-256 of the concatenated hexadecimal strings.
- `sequences`: one digest per training step; the last equals the named digest.
- `optimizer_state_sha256` and `resume_state_sha256` are one-way SHA-256 digests over a fixed, canonical encoding of the optimizer state and of the full state needed to resume.
- Dates are in UTC+7. Weight sizes use 1 GB = 1,000,000,000 bytes.

## Limits

- These are public summaries of measurements made by Idemcore. The checker confirms that the published records are intact and consistent with each other. It does not re-run training or inference.
- The receipts in this Zenodo bundle are not signed. Compare `bundle_merkle_root` with the value printed in the report. Training API receipts are Ed25519-signed in the default API response.
- A comparison of receipt digests establishes that the recorded results are identical. It does not itself re-run either training job.
- Trained weights, checkpoints and the runtime are not included. Digests without published leaves cannot be recomputed from this bundle.
- `comparison: single-device` means no cross-vendor comparison was made.
- For the compressed models, bit identity covers inference only.
- Speed and memory figures are relative to Idemcore's own reference implementations.
- This format is separate from the log format checked by `idemcore-verify`.

## Run the tests

```bash
python3 -m pip install 'cryptography>=41'
python3 -m unittest discover -s proof-of-training -p 'test_*.py' -v
```

The tests run offline and generate ephemeral signing keys.

## License

Apache-2.0 (see `../LICENSE`). The license covers these files only. Model names belong to their owners.
