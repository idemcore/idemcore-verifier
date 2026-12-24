# Idemcore hash log format

Status: draft. This verifier (0.4.0 and later) checks one format:
**format v2** (`idemcore-log/v2`), which uses SHA-256 for every per-position
digest and for the chain.

Logs written in the earlier format (no `FORMAT idemcore-log/v2` line, `ALL`
chain line) are no longer checked by this verifier: it reports them as not
format v2. Published logs have been re-issued in format v2; see
[EVIDENCE.md](EVIDENCE.md) for the list and the few still pending.

The verifier treats every per-position digest as an opaque value. It never
needs the data a digest was computed from; it only compares digests and
chains them.

## Format v2

### Lines

```
FORMAT idemcore-log/v2
<pi> <j> <h> <hc>
...
CHAIN <64 hex>
```

| field | type | meaning |
|---|---|---|
| `pi` | decimal | payload (sequence / request) index |
| `j` | decimal | position inside the payload (0-based) |
| `h` | 64 hex | SHA-256 digest of the engine's complete output at this position |
| `hc` | 64 hex | SHA-256 digest of the engine's choice output at this position, or the SHA-256 of the empty string (`e3b0c442…b855`) when the engine records none |

Rules:

* The `FORMAT idemcore-log/v2` line comes before the first position line.
  Comment lines (`#`) may precede it.
* Position lines are in **canonical form**: decimal `pi` and `j` without
  leading zeros, lowercase hex, exactly one space between fields, no
  trailing spaces. Every line ends in LF, the last line too.
* A log holds printable ASCII (0x20 to 0x7E) and LF. A control character
  (NUL, DEL, tab), a byte order mark or any other non-ASCII character is not
  valid, in comments too.
* A `(pi, j)` pair appears at most once.
* Exactly one `CHAIN` line. Five- or six-field position lines, 16-hex digests
  and `ALL` / `SEAL` lines are not valid in a v2 log.

### Transition profile (0.5 line)

A few stricter rules are accepted with a warning in the 0.5 line and rejected
from 1.0.0. The check result lists each one under `warnings`, starting with its id.

| id | rule | 0.5 line | 1.0.0 |
|---|---|---|---|
| T-1 | no empty line in a log | accept with warning | reject |
| T-2 | `pi` and `j` are at most 2^53-1 | accept with warning | reject |

The same ids T-3 to T-7 apply to receipts and key sets; see the README and
CHANGELOG.md. `idemcore-verify check --strict` already treats a warning as a failure.

### Chain

```
CHAIN = SHA-256( "idemcore-log/v2\n" || L1 || L2 || ... || Ln )
```

where `Li` is the i-th position line in file order, in canonical form,
including its trailing `\n`. Because the chain covers `pi` and `j` as well
as both digests, it commits to which positions were logged, their order and
every digest. Any change to a position line changes `CHAIN`.

Anyone can recompute it with standard tools, without this verifier:

```sh
(printf 'idemcore-log/v2\n'; grep -E '^[0-9]' run.log) | sha256sum
```

### Comparing two v2 logs

Two runs agree at a position when both `h` and `hc` are equal. Two logs over
the same positions in the same order have equal `CHAIN` exactly when every
line is equal (up to SHA-256 collisions). Logs that cover different subsets
have different `CHAIN` values; compare them line by line with `--subset`.
A log that is not format v2 is reported as such and never compared.

### Example

[tests/vectors/v2_example.log](tests/vectors/v2_example.log) is a synthetic
test vector (not a model run) with eight positions and
`CHAIN f4ce37fdf9cbcb300331d0c8e04cca6586276e0365156d009f6d89ef342c8a6c`.

## Other lines

* Lines starting with `#` are comments.
* Other lines that start with a keyword (not a number) are reserved for
  future versions and ignored. Defined keywords: `FORMAT`, `CHAIN`.
* Files may be gzipped (`.log.gz`).

## Multi-sequence logs

A log may interleave several independent sequences. Each position line then
starts with a sequence index:

```
FORMAT idemcore-log/v2
<s> <pi> <j> <h> <hc>
CHAIN <s> <64 hex>
```

* `s` (decimal) is the sequence index. Fields after it are exactly as in the
  single-sequence line.
* `CHAIN <s>` is the chain of sequence `s`, computed as for a single-sequence log
  over that sequence's lines in file order (lines of other sequences are skipped;
  the sequence index is not part of the hashed line). One `CHAIN` line per sequence.
* Sequence indices `≥ 1000` are auxiliary: they have no `CHAIN` line, but every one of their
  position lines is still compared against the reference.
* A sequence may contain the same `(pi, j)` more than once; every occurrence must match the reference.
* `STREAMS` digest (not stored in the file, computed by the verifier):
  `SHA-256( "idemcore-log/v2-streams\n" || for each s: "<s> <CHAIN[s]>\n" )`
  over every sequence with a `CHAIN` line, in ascending `s`.

`python3 -m idemcore_verify check-batch` recomputes every sequence's chain and
the `STREAMS` digest; `compare-batch REF LOG` checks every row of `LOG`
against a single-sequence reference keyed by `(pi, j)`.

## Producing a log from your own engine

Nothing in the format is specific to Idemcore. Any engine can emit format v2:
serialize its complete output at each position to bytes in a fixed, documented
way, write the SHA-256 of those bytes as `h`, and either write the SHA-256 of
its choice output as `hc` or the SHA-256 of the empty string. Then write the
`FORMAT` line first and the `CHAIN` line last. `idemcore_verify.core.format_v2_log()`
is a reference writer, and `step_digest()` computes one digest. That is
enough to test an engine's run-to-run and cross-device reproducibility with
this tool.

## Signed refusal canonical JSON (draft)

`idemcore_verify/signed_refusal.py` (library only, draft, for
`draft-wick-ai-inference-receipt-02`) computes `request_digest` as the SHA-256 of the canonical
JSON of the refused request: keys sorted, no whitespace, UTF-8, whole numbers only. No normalisation is applied before hashing:

* Strings are hashed as their UTF-8 code points, with no NFC/NFD normalisation
  (as in RFC 8785), so a payee name that differs from NFC to NFD changes the digest.
* Numeric strings are not normalised: `"150.0"` and `"150.00"` are different strings.
* Every JSON floating-point number is rejected (`E_REFUSAL_NON_INTEGER_NUMBER`),
  including integral floats such as `150.0`. A verifier whose JSON parser reads
  `150.0` as `150` must inspect the raw JSON number tokens.
* Keys are sorted by Unicode code point, which matches the UTF-16 code unit
  order of RFC 8785 for keys within the Basic Multilingual Plane.

`tests/vectors/signed_refusal_vectors.json` holds the canonicalisation vectors
`replay-integral-float-amount`, `replay-string-amount-format` and `replay-payee-unicode-nfd`.

Raw JSON text: `check_signed_refusal` works on values a JSON parser has already produced. Some differences exist
in the JSON text, so `check_signed_refusal_json(refusal_text, request_text, ...)` reads the raw text of the
refusal and of the presented request first:

* Duplicate object keys, at any depth, are rejected (`E_REFUSAL_DUPLICATE_KEY`); no occurrence is picked,
  because last-wins and first-wins parsers would pick different values.
* A number token with a fraction part or an exponent is a float, so `150.0`, `1.5e2` and `15e1` are rejected
  (`E_REFUSAL_NON_INTEGER_NUMBER`).
* `NaN`, `Infinity` and `-Infinity` are rejected as invalid JSON (`E_REFUSAL_INVALID_JSON`).

`tests/vectors/signed_refusal_vectors.json` also holds the raw-token vectors `replay-duplicate-key-amount`
and `replay-exponent-form-amount`, whose presented request is stored as raw JSON text in `request_json`.
