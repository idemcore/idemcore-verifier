# Test vector index

Every file in `tests/vectors/` is listed here. Commands run from the repository root with `python3 -m idemcore_verify`.
Signature checks need the `cryptography` package (`pip install 'idemcore-verify[receipt]'`).

The test keys are throwaway Ed25519 keys. Only the public halves are stored; the private halves were discarded after signing.

Without `--key`, `receipt` fails closed (exit 1). `--structural-only` checks the fields and the log without the signature and prints `UNVERIFIED (signature not checked)`, never `OK`.

| File | Kind | Purpose | Command | Exit | Expected output contains | Needs cryptography | Expected check | SHA-256 |
|---|---|---|---|---|---|---|---|---|
| `v2_example.log` | log | synthetic format v2 log, 8 positions, CHAIN f4ce37fd...8a6c | `check tests/vectors/v2_example.log` | 0 | `OK` | no | - | `d2a1890ebf0a9099d8eb7605b31ad0abe1f8fe70b2efac2ca1f79556f8d152f5` |
| `r6_draft.log` | log | format v2 log of the r6-draft receipt vectors, 9 positions, CHAIN 2d21fae4...8f1a | `check tests/vectors/r6_draft.log` | 0 | `OK` | no | - | `fb8eb1cdc7356460aab2cc5a7a91154aae1cc9979eea10ed2c4fe5987fd36d83` |
| `r6_draft_receipt.json` | receipt, positive | r6-draft receipt, hash_only, signed with the test key | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 0 | `signature ok` | yes | - | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_receipt_optional.json` | receipt, positive | r6-draft receipt with request_id and attachments, signed with the optional test key | `receipt tests/vectors/r6_draft_receipt_optional.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_optional_key.jwk.json` | 0 | `signature ok` | yes | - | `f0f78ea7794464c4be43a9a1dd3c1a172a507b12c4d8d7118fc05680cc0167c6` |
| `r6_draft_share.json` | receipt + log, positive | public share / API log response holding the receipt and log_text in one file | `receipt tests/vectors/r6_draft_share.json --key tests/vectors/r6_draft_test_key.jwk.json` | 0 | `signature ok` | yes | - | `ff251977d1cc02cada66d24a4db4b03dc69491a0c9a39db4f995f0a572dde36c` |
| `r6_draft_test_key.jwk.json` | public key | throwaway Ed25519 test key (public half only) for r6_draft_receipt and r6_draft_share | - | - | - | no | - | `1fd4a3c8d7c055ceb9e0a638e34b2f8b4e66f8502402bfc014754e9f37fdc62c` |
| `r6_draft_optional_key.jwk.json` | public key | throwaway Ed25519 test key (public half only) for r6_draft_receipt_optional; wrong key for r6_draft_receipt | - | - | - | no | - | `24753c4612786d0bc09de7373ebe83c9ce48a58f6f9a3c92d35f1178524e2d39` |
| `r6_draft_receipt.json` | receipt, structural | same receipt checked without a key, with --structural-only | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --structural-only` | 0 | `UNVERIFIED (signature not checked)` | no | - | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_receipt.json` | receipt, fail-closed | same receipt checked without a key and without --structural-only | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log` | 1 | `signature not checked` | no | `E_SIGNATURE_NOT_CHECKED` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_negative_tampered_signature.json` | receipt, negative | r6_draft_receipt with one signature character changed | `receipt tests/vectors/r6_draft_negative_tampered_signature.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `bd3b7ef0823534761c0e8b287268fa50e200a66e233bc926dcf4e20aa4ea4a93` |
| `r6_draft_negative_tampered_output_hash.json` | receipt, negative | r6_draft_receipt with one character of output_token_hash changed | `receipt tests/vectors/r6_draft_negative_tampered_output_hash.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `225813ce1bc670cd773edaff812da9bdae351e6843a314f4dbb1de4a450cdfc1` |
| `r6_draft_negative_tampered_log_chain.json` | receipt, negative | r6_draft_receipt with one character of log_chain changed | `receipt tests/vectors/r6_draft_negative_tampered_log_chain.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `log_chain mismatch` | yes | `E_LOG_CHAIN_MISMATCH` | `2637ba7fe02811e7e530d05dbc2f09871d1dbdcf89c302508606aa04f78cc13c` |
| `r6_draft_negative_tampered_log.log` | log, negative | r6_draft.log with one digest character changed | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft_negative_tampered_log.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `CHAIN mismatch` | yes | `E_LOG_INVALID` | `34707431ab2729c8d0bbab2c07701b09efcf2c1ad477341aa40684301e9a9f65` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt checked with the wrong public key | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_optional_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_disclosure_hash_only_receipt.json` | receipt, positive | r6-draft hash_only receipt with salted commitments, signed with the disclosure test key | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_hash_only.json` | 0 | `disclosure ok` | yes | - | `b49c4e24b612a134bbe5ece5fd601ccf8c7b43207a37695d5d6b2af6921e3972` |
| `r6_draft_disclosure_hash_only.json` | disclosure, positive | salt, messages, output token ids and answer text that open the hash_only disclosure receipt | - | - | - | no | - | `6d532d9fc048b6285e420d3b5ffe57eee2f22a4fe46cbf6dff1639d50ec1b8e6` |
| `r6_draft_disclosure_full_receipt.json` | receipt, positive | r6-draft full receipt with unsalted commitments, signed with the disclosure test key | `receipt tests/vectors/r6_draft_disclosure_full_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_full.json` | 0 | `disclosure ok` | yes | - | `5a3cc98ceee96079e9eb7cdb8542a51497ffc2c906b199e7a3738bebc668215a` |
| `r6_draft_disclosure_full.json` | disclosure, positive | messages, output token ids and answer text for the full disclosure receipt (no salt) | - | - | - | no | - | `be2b4c838be361bd007717cf79b74ed8ba5acdab06bcebfd13c0e24ae85dee35` |
| `r6_draft_disclosure_key.jwk.json` | public key | throwaway Ed25519 test key (public half only) for the disclosure receipts | - | - | - | no | - | `2378938ee8f3ba896753c7008b553230dcfa826ac6df77733a683bac4578c21b` |
| `r6_draft_disclosure_hash_only_wrong_messages.json` | disclosure, negative | disclosure with different messages | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_hash_only_wrong_messages.json` | 1 | `prompt_hash does not match` | yes | `E_DISCLOSURE_PROMPT_MISMATCH` | `0273ca199113194ffef2ca2db898d9d055dfed618105e38826a92838c97915db` |
| `r6_draft_disclosure_hash_only_missing_salt.json` | disclosure, negative | disclosure for the hash_only receipt without the salt | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_hash_only_missing_salt.json` | 1 | `needs the salt` | no | `E_DISCLOSURE_SALT_REQUIRED` | `be2b4c838be361bd007717cf79b74ed8ba5acdab06bcebfd13c0e24ae85dee35` |
| `r6_draft_domain_receipt.json` | receipt, positive | r6_draft_receipt re-signed with the domain test key and the spec domain-separation prefix (control for the wrong-prefix vector) | `receipt tests/vectors/r6_draft_domain_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_domain_key.jwk.json` | 0 | `signature ok` | yes | - | `2b3b978a2d1ba7eef316a33f202b7ac55b7ba536b2731bca8de5f428dd93e683` |
| `r6_draft_domain_key.jwk.json` | public key | throwaway Ed25519 test key (public half only) for r6_draft_domain_receipt and the wrong-prefix vector | - | - | - | no | - | `52aeea957cfcd20a523932965b3cbb68182f6732a8bef8d1cbe77f163214ad41` |
| `r6_draft_negative_wrong_domain_prefix.json` | receipt, negative | same body as r6_draft_domain_receipt, signed with the domain test key but with a different domain-separation prefix | `receipt tests/vectors/r6_draft_negative_wrong_domain_prefix.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_domain_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `0b7cbbacea1d4b1a72aa50f4e362e4d37f1eed8442e04718cccf18d68bf5c277` |
| `r6_draft_negative_float.json` | receipt, negative | r6_draft_receipt with variant written as the floating-point value 0.5 | `receipt tests/vectors/r6_draft_negative_float.json tests/vectors/r6_draft.log --structural-only` | 1 | `non-integer number` | no | `E_NON_INTEGER_NUMBER` | `d16bf9e560671d4e45ca8d5991bd7580faf8ca03b0855692ea302e9ec08869f9` |
| `r6_draft_negative_nesting_depth.json` | receipt, negative | r6_draft_receipt with an extra field nested 40 levels deep (limit 32) | `receipt tests/vectors/r6_draft_negative_nesting_depth.json tests/vectors/r6_draft.log --structural-only` | 1 | `JSON nesting is deeper than 32` | no | `E_JSON_DEPTH` | `8cdb161a0aa5844d9cee45eaafdcf62462bee858feee284a38ef598d554c4c4b` |
| `r6_draft_negative_invalid_json.json` | receipt, negative | r6_draft_receipt with a doubled comma | `receipt tests/vectors/r6_draft_negative_invalid_json.json tests/vectors/r6_draft.log --structural-only` | 1 | `Expecting property name` | no | `E_JSON_INVALID` | `2974c9e2f8790dd41b1199352c2f64baefc7436e8586c5ecd4e5ca7dff894b6d` |
| `r6_draft_negative_not_object.json` | receipt, negative | a JSON array instead of a receipt object | `receipt tests/vectors/r6_draft_negative_not_object.json tests/vectors/r6_draft.log --structural-only` | 1 | `receipt is not a JSON object` | no | `E_NOT_OBJECT` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `r6_draft_negative_receipt_version.json` | receipt, negative | receipt_version is not r6-draft | `receipt tests/vectors/r6_draft_negative_receipt_version.json tests/vectors/r6_draft.log --structural-only` | 1 | `is not r6-draft` | no | `E_RECEIPT_VERSION` | `aea9c9a5de639277fc996f86b0b46b5fb43ee675fd31753bcc85e425777de233` |
| `r6_draft_negative_missing_field.json` | receipt, negative | required field model_id removed | `receipt tests/vectors/r6_draft_negative_missing_field.json tests/vectors/r6_draft.log --structural-only` | 1 | `missing field model_id` | no | `E_MISSING_FIELD` | `4afd09fa41662ddd46cb66815afa4b0a4f041ab5426a7f28cc20ac6c6aa38fe0` |
| `r6_draft_negative_field_type.json` | receipt, negative | model_id is a number | `receipt tests/vectors/r6_draft_negative_field_type.json tests/vectors/r6_draft.log --structural-only` | 1 | `field model_id must be str` | no | `E_FIELD_TYPE` | `6337706d4f83a580890a511bb5807359ea557f6790e9adc5abf57b888aa656ac` |
| `r6_draft_negative_unknown_field.json` | receipt, negative | an extra field the schema does not define | `receipt tests/vectors/r6_draft_negative_unknown_field.json tests/vectors/r6_draft.log --structural-only` | 1 | `unknown field` | no | `E_UNKNOWN_FIELD` | `6686733880e849944e6fe14a7d50eb2d196c30c00d8b9e5458d7f06e7df9a67b` |
| `r6_draft_negative_attachments_format.json` | receipt, negative | attachments is an empty list | `receipt tests/vectors/r6_draft_negative_attachments_format.json tests/vectors/r6_draft.log --structural-only` | 1 | `attachments must be a non-empty list` | no | `E_ATTACHMENTS_FORMAT` | `93c10c5b1cb9e583e7a7f09478babc37e194f320cd3d3a54b981cfa28b12533e` |
| `r6_draft_negative_hash_format.json` | receipt, negative | weights_hash in uppercase hex | `receipt tests/vectors/r6_draft_negative_hash_format.json tests/vectors/r6_draft.log --structural-only` | 1 | `must be 64 lowercase hex` | no | `E_HASH_FORMAT` | `304ceea80e9e68d6a785ffdb0739c9cbe7b89d54bf288277589bc27ffb7ddd8f` |
| `r6_draft_negative_integer_range.json` | receipt, negative | prompt_tokens is 2^53 | `receipt tests/vectors/r6_draft_negative_integer_range.json tests/vectors/r6_draft.log --structural-only` | 1 | `above 2^53-1` | no | `E_INTEGER_RANGE` | `94ed72e5dc24c5bcb91bc90ad3729596adedcbc4c87f3611de5051ca24d3c038` |
| `r6_draft_negative_log_format.json` | receipt, negative | log_format is not idemcore-log/v2 | `receipt tests/vectors/r6_draft_negative_log_format.json tests/vectors/r6_draft.log --structural-only` | 1 | `log_format must be` | no | `E_LOG_FORMAT` | `834fbd501166564df39d1a3395b5c3ff7775b5f3a7dfd85ee8443a3c8764422c` |
| `r6_draft_negative_privacy.json` | receipt, negative | privacy is neither hash_only nor full | `receipt tests/vectors/r6_draft_negative_privacy.json tests/vectors/r6_draft.log --structural-only` | 1 | `privacy must be` | no | `E_PRIVACY` | `c5e6ababe8aeafb0704cb708c9840e54633fd18d164571f9c489db1d4cd1b85c` |
| `r6_draft_negative_token_counts.json` | receipt, negative | prompt_tokens is 0 | `receipt tests/vectors/r6_draft_negative_token_counts.json tests/vectors/r6_draft.log --structural-only` | 1 | `token counts out of range` | no | `E_TOKEN_COUNTS` | `035d1593e076cc7f7e4e27a174bbef7afcf13231a64f5a3300a3367256dda2aa` |
| `r6_draft_negative_issued_at_format.json` | receipt, negative | issued_at is not RFC 3339 UTC | `receipt tests/vectors/r6_draft_negative_issued_at_format.json tests/vectors/r6_draft.log --structural-only` | 1 | `issued_at must be RFC 3339` | no | `E_ISSUED_AT_FORMAT` | `b0356e764e0d6e8a88764c6a0a2e30ae4cfa3e0565c242215ae9bf414aff43da` |
| `r6_draft_negative_issued_at_calendar.json` | receipt, negative | issued_at is 30 February | `receipt tests/vectors/r6_draft_negative_issued_at_calendar.json tests/vectors/r6_draft.log --structural-only` | 1 | `not a real calendar date` | no | `E_ISSUED_AT_CALENDAR` | `ca5e06d946574b39f9c0b3e76c0bd21ac84bc8a812f425df3031ba7a57e9a9d4` |
| `r6_draft_negative_key_id_format.json` | receipt, negative | key_id has the wrong format | `receipt tests/vectors/r6_draft_negative_key_id_format.json tests/vectors/r6_draft.log --structural-only` | 1 | `key_id must be` | no | `E_KEY_ID_FORMAT` | `d4c3fdba35950539c510337b6105a2f86d1225fb0394774986badf8ea0fb2fe0` |
| `r6_draft_negative_signature_format.json` | receipt, negative | signature is too short | `receipt tests/vectors/r6_draft_negative_signature_format.json tests/vectors/r6_draft.log --structural-only` | 1 | `signature must be 86` | no | `E_SIGNATURE_FORMAT` | `e65a0fb2f3b7e250c762bde881aba8ed0dff2d810a88bf1b154ae1d41b4e648b` |
| `r6_draft_negative_position_count.json` | receipt, negative | output_tokens is 4 but the log covers 3 output positions | `receipt tests/vectors/r6_draft_negative_position_count.json tests/vectors/r6_draft.log --structural-only` | 1 | `log covers` | no | `E_POSITION_COUNT` | `ba5f636e084ed070299ad7186a0a08dce948148077d028418e1fed02fe1e172c` |
| `r6_draft_negative_strict_t3.json` | receipt, negative | variant written as 0.0 (transition warning T-3), checked with --strict | `receipt tests/vectors/r6_draft_negative_strict_t3.json tests/vectors/r6_draft.log --structural-only --strict` | 1 | `warning T-3` | no | `E_STRICT_WARNING` | `743e27b2e40dce37e87ccca40fe545b3d4c7642f025603b791e8f18b6d22a425` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt without a log file, and the file is not a share / API JSON | `receipt tests/vectors/r6_draft_receipt.json --structural-only` | 1 | `no log given` | no | `E_NO_LOG` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_negative_share_log_format.json` | receipt + log, negative | r6_draft_share with log_format idemcore-log/v1 | `receipt tests/vectors/r6_draft_negative_share_log_format.json --structural-only` | 1 | `log_format is` | no | `E_SHARE_LOG_FORMAT` | `d677275c86013a76eda6443d96646548467c75fe81334090157e20b0fb4ab738` |
| `r6_draft_negative_invalid_key.jwk.json` | public key | a public key whose x is not 32 bytes | - | - | - | no | - | `18d841fbbb1a0595bd916c0f44811530e9a64639d8cab2f1df0aad8d988c0fa4` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt checked with an invalid public key | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_negative_invalid_key.jwk.json` | 1 | `x must be base64url of 32 bytes` | yes | `E_KEY_INVALID` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_negative_key_file_invalid.json` | public key | a --key file that is not JSON | - | - | - | no | - | `d3d5d4c690f8e50790e9310d26547159fddaaf0138dd2d9d846f6a3a627ab04f` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt checked with a --key file that is not JSON | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_negative_key_file_invalid.json` | 1 | `Expecting property name` | no | `E_KEY_FILE_INVALID` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_disclosure_negative_not_object.json` | disclosure, negative | disclosure that is a JSON array | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_not_object.json` | 1 | `disclosure is not a JSON object` | yes | `E_DISCLOSURE_NOT_OBJECT` | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| `r6_draft_disclosure_negative_salt_format.json` | disclosure, negative | disclosure whose salt is not base64url | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_salt_format.json` | 1 | `salt is not base64url` | yes | `E_DISCLOSURE_SALT_FORMAT` | `62333d0082811de361e04c2eb30a8fa1a5fb2e9f8d79821ba5a944503b12aee3` |
| `r6_draft_disclosure_negative_token_ids.json` | disclosure, negative | disclosure whose output_token_ids is a string | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_token_ids.json` | 1 | `output_token_ids must be a list` | yes | `E_DISCLOSURE_TOKEN_IDS` | `a436cff9d53951220c06eeb0d5a6f349d5b504dc15d3bd42347f3c42917df2a4` |
| `r6_draft_disclosure_negative_output_mismatch.json` | disclosure, negative | disclosure with changed output token ids | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_output_mismatch.json` | 1 | `output_token_hash does not match` | yes | `E_DISCLOSURE_OUTPUT_MISMATCH` | `8b7f9fa7b2de12ea978044f1e539bc74d7968a716c2fec1824db286023674fab` |
| `r6_draft_disclosure_negative_text_mismatch.json` | disclosure, negative | disclosure with changed answer text | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_text_mismatch.json` | 1 | `output_text_hash does not match` | yes | `E_DISCLOSURE_TEXT_MISMATCH` | `bc40d3392e82f9cefefc39cda86eb81da2ecf49584d296e918b26aca62a7aa64` |
| `r6_draft_disclosure_negative_text_type.json` | disclosure, negative | disclosure whose output_text is a number | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_text_type.json` | 1 | `output_text must be a string` | yes | `E_DISCLOSURE_TEXT_TYPE` | `e6b9fd72ed221e0cc78ccb0654bd10c23655f884bad806c1b4a32bec50b28325` |
| `r6_draft_disclosure_negative_empty.json` | disclosure, negative | disclosure with only the salt | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_empty.json` | 1 | `supplies nothing to check` | yes | `E_DISCLOSURE_EMPTY` | `2da11059ec3a11a543dfdf33f7fbc7c94ec5138fd2a35d10c6964c929fece747` |
| `r6_draft_disclosure_negative_unreadable.json` | disclosure, negative | disclosure file that is not JSON | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_unreadable.json` | 1 | `Expecting property name` | no | `E_DISCLOSURE_UNREADABLE` | `92072df399cb74703f8e86f450d552bc0bb01eeeb98a90985a1b7772c8fd0016` |
| `r6_draft_negative_no_text_hash_receipt.json` | receipt, negative | hash_only disclosure receipt with output_text_hash removed, checked with the hash_only disclosure | `receipt tests/vectors/r6_draft_negative_no_text_hash_receipt.json tests/vectors/r6_draft.log --structural-only --disclosure tests/vectors/r6_draft_disclosure_hash_only.json` | 1 | `receipt has no output_text_hash` | no | `E_DISCLOSURE_NO_TEXT_HASH` | `435b24c7372f606e837ab00a7eeea79bfa492015de43475b03c1ccd606a09065` |
| `r6_draft_receipt.json` | receipt, negative | --key together with --structural-only (usage error) | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --structural-only` | 2 | `cannot be used together` | no | `E_USAGE` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_receipt.json` | receipt, negative | the log file does not exist | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/does_not_exist.log --structural-only` | 1 | `No such file or directory` | no | `E_INPUT_UNREADABLE` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_disclosure_negative_salt_short.json` | disclosure, negative | hash_only disclosure whose salt is 8 bytes (shorter than the 16-byte minimum) | `receipt tests/vectors/r6_draft_disclosure_hash_only_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_disclosure_key.jwk.json --disclosure tests/vectors/r6_draft_disclosure_negative_salt_short.json` | 1 | `at least 16 bytes` | yes | `E_DISCLOSURE_SALT_TOO_SHORT` | `e10b44dd79d8dd368a8a311723576f4bcf5844c32ce8e10ae7f95406d8dfc554` |
| `r6_draft_set_positive.json` | receipt set, positive | two receipts with different receipt_id values, each with its log_text, signed with the test key and the optional test key | `receipt-set tests/vectors/r6_draft_set_positive.json --key tests/vectors/r6_draft_set_keys.jwks.json` | 0 | `2 receipts` | yes | - | `547d4d3374cbddbf3c31ec0c40eb18d791e88ba5411f7590a00bb066cf015971` |
| `r6_draft_set_files_positive.json` | receipt set, positive | the same two receipts, named by file (receipt and log relative to the set file) | `receipt-set tests/vectors/r6_draft_set_files_positive.json --key tests/vectors/r6_draft_set_keys.jwks.json` | 0 | `2 receipts` | yes | - | `b5d008d406e4afc4064e638db84f2656d39b4defb17384a1f07151ac7a3df8f6` |
| `r6_draft_set_keys.jwks.json` | public key set | the two throwaway test keys (public halves only) for the receipt set vectors | - | - | - | no | - | `f9080c58ed4a6725e83f057caf8760cc479a6a475f3e49b9f3e6d54c4c055ebe` |
| `r6_draft_set_positive.json` | receipt set, fail-closed | the positive receipt set checked without a key and without --structural-only | `receipt-set tests/vectors/r6_draft_set_positive.json` | 1 | `signature not checked` | no | `E_SIGNATURE_NOT_CHECKED` | `547d4d3374cbddbf3c31ec0c40eb18d791e88ba5411f7590a00bb066cf015971` |
| `r6_draft_set_negative_duplicate_receipt_id.json` | receipt set, negative | three receipts, each valid and correctly signed; the third repeats the receipt_id of the first | `receipt-set tests/vectors/r6_draft_set_negative_duplicate_receipt_id.json --key tests/vectors/r6_draft_set_keys.jwks.json` | 1 | `already used by` | yes | `E_DUPLICATE_RECEIPT_ID` | `525e8b2aa8bccaad6a11f6633866d33af1a2fbbd6504493ed50c071fd6ee0519` |
| `r6_draft_set_negative_format.json` | receipt set, negative | receipt set with an empty receipts list | `receipt-set tests/vectors/r6_draft_set_negative_format.json --structural-only` | 1 | `has no receipt` | no | `E_RECEIPT_SET_FORMAT` | `e482ded44de8443546e207fa41358de2e836b24304297298481b36c6cebddbd4` |
| `r6_draft_trust_active.json` | trust file | trust file listing the test key, valid from 2026-01-01, not revoked | - | - | - | no | - | `45f55e7f981c7782b7aade45374c4a8f55b3ba0310da7e85088cfd71e7e28c07` |
| `r6_draft_receipt.json` | receipt, positive | r6_draft_receipt checked with the active trust file | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_active.json` | 0 | `trusted at issued_at yes` | yes | - | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_trust_rotated_after_issued.json` | trust file | trust file: the test key was rotated out on 2026-12-10, after the receipt's issued_at | - | - | - | no | - | `b3192b49738477de77b6554a984e3f88e955e96720d4ee8dbd43a89d3a54f0eb` |
| `r6_draft_receipt.json` | receipt, positive | r6_draft_receipt checked with a key rotated out after issued_at (still trusted at issued_at) | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_rotated_after_issued.json` | 0 | `trusted at issued_at yes` | yes | - | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_trust_compromised.json` | trust file | trust file: the test key was compromised on 2026-12-01, before the receipt's issued_at | - | - | - | no | - | `364eeae0d70db07ae34c0b8b6d10ec4cb18b39c3519eb00fa2c758a666b8499a` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt (signature valid) checked with a key compromised before issued_at | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_compromised.json` | 1 | `was revoked (compromised)` | yes | `E_KEY_REVOKED` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_trust_revoked_at_issued.json` | trust file | trust file: the test key was revoked at exactly the receipt's issued_at | - | - | - | no | - | `f60e752cdddfba06f4086e91e8d9199ccab454344f47e6def10aa4f745c1dc42` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt (signature valid) checked with a key revoked at issued_at | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_revoked_at_issued.json` | 1 | `at or before issued_at` | yes | `E_KEY_REVOKED` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_trust_other_key.json` | trust file | trust file that lists only the optional test key | - | - | - | no | - | `0bec22061cc6725b4cbd80915ba1f46453b7873a7344a10e5f0e229fdd46f3e5` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt (signature valid) whose key is not listed in the trust file | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_other_key.json` | 1 | `is not in the trust file` | yes | `E_KEY_NOT_TRUSTED` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_trust_expired.json` | trust file | trust file: the test key's not_after is 2026-12-01, before the receipt's issued_at | - | - | - | no | - | `f3c70b14a6920fd090dba106ae41d5486e5f909efd070f4c0a2031d1e73cee31` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt (signature valid) issued after the key's not_after | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_expired.json` | 1 | `is after the key's not_after` | yes | `E_KEY_NOT_TRUSTED_AT_ISSUED_AT` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_trust_negative_invalid.json` | trust file | trust file whose revoked_at is not a timestamp | - | - | - | no | - | `f0367817382f38ee4f6c15af380691e0bbe65e42c8e3d36c027727d6aa652cca` |
| `r6_draft_receipt.json` | receipt, negative | r6_draft_receipt checked with an invalid trust file | `receipt tests/vectors/r6_draft_receipt.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json --trust tests/vectors/r6_draft_trust_negative_invalid.json` | 1 | `trust file:` | no | `E_TRUST_FILE_INVALID` | `5d1806deb37bf79d0592b0012fc7df9646989bca639a9ce7341923ee73569072` |
| `r6_draft_negative_null_optional_field.json` | receipt, negative | r6_draft_receipt with the optional field request_id present as null (an absent optional field is omitted, never null) | `receipt tests/vectors/r6_draft_negative_null_optional_field.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `field request_id must be str` | no | `E_FIELD_TYPE` | `0a3a589a0ed4b5f59f02a9e0210e9c3d4bc84eee6984f9da48e008fee8bcfc07` |
| `r6_draft_canonical_preimage.json` | canonical preimage | expected canonical JSON bytes (hex) and SHA-256 of r6_draft_receipt without signature, and of the signing preimage (domain prefix + canonical JSON) | - | - | - | no | - | `2b7df2a9053a03a45031baa9d02b7e824786f7e9ac2d3f9c309a7f8cf2e3974e` |
| `ed25519_strict_vectors.json` | Ed25519 strict vectors | strict Ed25519 acceptance vectors (valid signature, S + L, small-order A with S = 0, non-canonical A encodings, valid A with small-order R); checked by tests/test_strict_ed25519.py, not by a command | - | - | - | no | - | `92a09271627182b12de0fa4384fa532998909fac9a5ae766e8936c1754f5fb93` |
| `r6_draft_negative_strict_ed25519_s_plus_l.json` | receipt, negative | r6_draft_receipt with S replaced by S + L (non-canonical S) | `receipt tests/vectors/r6_draft_negative_strict_ed25519_s_plus_l.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `798c7c8ec5d9e01ab9ba14b20d17e335a521482083b7078d75a2dae252e0deb7` |
| `r6_draft_negative_strict_ed25519_small_order_identity_key.json` | receipt, negative | r6_draft_receipt under the small-order identity public key with the zero signature (R = identity, S = 0); accepted by the bare library check before the strict checks | `receipt tests/vectors/r6_draft_negative_strict_ed25519_small_order_identity_key.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_strict_ed25519_small_order_identity_key_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `bcfceedd642a0888f2670509bc038362b64e8d9eff2baf793888d0aba06deb12` |
| `r6_draft_strict_ed25519_small_order_identity_key_key.jwk.json` | public key | public key for r6_draft_negative_strict_ed25519_small_order_identity_key.json (small-order or non-canonical Ed25519 encoding, used only as a negative vector) | - | - | - | no | - | `d9e61e221feaf149a34857645a46aa4319a4a29a8d62902bad52bb92e8fee891` |
| `r6_draft_negative_strict_ed25519_noncanonical_identity_key_sign1.json` | receipt, negative | r6_draft_receipt under the non-canonical identity public key (x = 0, sign bit 1) with a zero-secret forgery; accepted by the bare library check before the strict checks | `receipt tests/vectors/r6_draft_negative_strict_ed25519_noncanonical_identity_key_sign1.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_strict_ed25519_noncanonical_identity_key_sign1_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `35ed20ff5ac9edec9b94ea8907c8829df583606eec0483d007c32c1980a26920` |
| `r6_draft_strict_ed25519_noncanonical_identity_key_sign1_key.jwk.json` | public key | public key for r6_draft_negative_strict_ed25519_noncanonical_identity_key_sign1.json (small-order or non-canonical Ed25519 encoding, used only as a negative vector) | - | - | - | no | - | `00a356ae5bda44af55a2db282cba01b01805a4d8e6508fab9872e8c27a2cd08c` |
| `r6_draft_negative_strict_ed25519_noncanonical_key_y_plus_p.json` | receipt, negative | r6_draft_receipt under the identity public key encoded with y = p + 1 (sign bit 1) with a zero-secret forgery; accepted by the bare library check before the strict checks | `receipt tests/vectors/r6_draft_negative_strict_ed25519_noncanonical_key_y_plus_p.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_strict_ed25519_noncanonical_key_y_plus_p_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `bc29a4fb4f6af40b43b9c44432c63ae76e750fdb35fd8e841a3900ba58ecf74c` |
| `r6_draft_strict_ed25519_noncanonical_key_y_plus_p_key.jwk.json` | public key | public key for r6_draft_negative_strict_ed25519_noncanonical_key_y_plus_p.json (small-order or non-canonical Ed25519 encoding, used only as a negative vector) | - | - | - | no | - | `d2144bace298b32aabf7ebf257f0ae69cd88cb50d18b28caf9aa2c0eaa646d4c` |
| `r6_draft_negative_strict_ed25519_small_order_r.json` | receipt, negative | r6_draft_receipt with the test key and a signature whose R is the identity and S = 0 | `receipt tests/vectors/r6_draft_negative_strict_ed25519_small_order_r.json tests/vectors/r6_draft.log --key tests/vectors/r6_draft_test_key.jwk.json` | 1 | `signature does not verify` | yes | `E_SIGNATURE_INVALID` | `0b530db784556fb89f5da39cc3b159cfff059cc6a586c1a26e1d4556f02ed28a` |
| `signed_refusal_vectors.json` | signed refusal vectors | signed refusal binding vectors for draft-wick-ai-inference-receipt-02 (valid signed refusal; same signature replayed against a changed payment amount, the same amount with a changed payee or currency, a changed mandate_version or a changed refusal_reason_code; unbound refusal without request_digest; small-order or non-canonical Ed25519 key or R; receipt domain prefix; floating-point amount; canonicalisation replays: integral float 150.0, string amount `"150.0"` vs `"150.00"`, NFC vs NFD payee; raw-token replays: duplicate key `amount_minor` 150 then 151, exponent form 1.5e2; Unicode-escape rows: payee `"Caf\u00e9"` accepted, duplicate key `payee` / `pay\u0065e` rejected); checked by tests/test_signed_refusal.py, not by a command | - | - | - | no | - | `0c59c890c879f8bd5f52f56e037e537cc0eb2779f878aa950d2003b5f2466ddc` |
| `receipt_canonical_vectors.json` | receipt canonical vectors | r2 receipt-layer canonical JSON, raw-JSON boundary (duplicate key, exponent form 1.5e2, NFC vs NFD payee, \u00e9 escape, non-BMP UTF-16 key order U+E000 vs U+10000), explicit L1/L2 reporting, unpaired UTF-16 surrogate (\ud800) and nested whole-number range (2^53 inside params_json) vectors, 8 rows, for draft-wick-ai-inference-receipt; checked by tests/test_receipt_r2.py, not by a command | - | - | - | no | - | `650d5bf17bfdf94ea677bbaa8feca7b3800d4b671d625b008c6de7babe47969f` |
| `pq_conformance_pack.json` | post-quantum receipt vectors | v5.1.0 post-quantum receipt conformance pack (3 positive profiles: ed25519+ml-dsa-65, ml-dsa-65, slh-dsa-sha2-128s; 14 negative tamper/downgrade/domain-separation vectors), NIST FIPS 204/205; checked by tests/test_pq_conformance_v51.py, not by a command | - | - | - | no | - | `378c400f6ed49f581861ca465edbcfb45f7b9be51006a6ff1715c2cde1810971` |
| `MANIFEST.sha256` | manifest | SHA-256 of every vector file in this directory (not INDEX.md or itself) | - | - | - | no | - | `89bcc154bc0246cac40129399cd08d61d27821b2670f91381ec9ba849cf3e516` |

## Other public receipt vectors

r2 receipts with disclosure, a legacy public token log and a signed audit export are published in the public repository [idemcore/idemcore-mcp](https://github.com/idemcore/idemcore-mcp), file `vectors/receipts-r2.json`. They are checked with the Idemcore SDKs, not with this verifier, which checks r6-draft receipts.

## Production verification key

The production receipt-signing public key (`kid` `ed25519:2fab59995ac55e4f`) is published on the specification page <https://idemcore.net/specs/receipt-log-hashchain> (section "Public key set") and bundled in the public SDKs. `GET https://api.idemcore.net/v1/keys` currently requires an API key, so it is not an anonymous download. Pin the key you trust and record where it came from.

## Check codes

Every rejection by the `receipt` command has one stable check code. With `--json`, the result carries a `check_codes` list
(one code per error, in the same order as `errors`; disclosure codes are included). Exit statuses, the existing JSON fields and
the text output are unchanged. The column **Expected check** above names the code that each negative vector must fail on;
`tests/test_vector_checks.py` runs every negative vector with `--json` and asserts that its `check_codes` contain exactly that code
(for `E_USAGE`, which exits 2 before any JSON is printed, it asserts the usage message).

Parser and domain-separation rules:

- **Non-integer numbers.** The canonical JSON form allows whole numbers only, written as integer literals; floating-point values
  MUST NOT appear. A receipt that contains a JSON number that is not a whole number (for example `0.5`) is rejected with
  `E_NON_INTEGER_NUMBER`. A whole number written with a fraction part or exponent (`0.0`, `2e1`) is the transition rule T-3:
  accepted with a warning in the 0.5 line, and a failure with `--strict` (`E_STRICT_WARNING`).
- **Nesting depth.** A receipt document nested deeper than `MAX_JSON_DEPTH = 32` levels (the top-level value is level 1;
  each object or array inside it adds one; brackets inside strings do not count) is rejected with `E_JSON_DEPTH` before any other check.
  Valid receipts nest at most 3 levels.
- **Domain-separation prefix.** The signature is checked over the spec prefix followed by the canonical JSON of the receipt
  without `signature`. A receipt signed with any other prefix does not verify and is rejected with `E_SIGNATURE_INVALID`.
  `r6_draft_domain_receipt.json` is the same body signed with the spec prefix and passes.

## Vector coverage per check

Positive receipt vectors (exit 0, including `--structural-only`): 9. Each positive vector passes every check below.

| Check code | Meaning | Positive vectors | Negative vectors |
|---|---|---|---|
| `E_INPUT_UNREADABLE` | an input file cannot be read, or is not UTF-8 text | 9 | 1 |
| `E_NO_LOG` | no log file was given and the JSON has no log_text | 9 | 1 |
| `E_JSON_INVALID` | the receipt file is not valid JSON (NaN and the infinities included) | 9 | 1 |
| `E_JSON_DEPTH` | the receipt JSON nests deeper than MAX_JSON_DEPTH | 9 | 1 |
| `E_SHARE_LOG_FORMAT` | a share / API JSON names a log_format other than idemcore-log/v2 | 9 | 1 |
| `E_KEY_FILE_INVALID` | the --key file is not JSON or holds no key | 9 | 1 |
| `E_DISCLOSURE_UNREADABLE` | the --disclosure file is not JSON | 9 | 1 |
| `E_NON_INTEGER_NUMBER` | a JSON number that is not a whole number (a floating-point value) | 9 | 1 |
| `E_NOT_OBJECT` | the receipt is not a JSON object | 9 | 1 |
| `E_RECEIPT_VERSION` | receipt_version is not r6-draft | 9 | 1 |
| `E_MISSING_FIELD` | a required field is missing | 9 | 1 |
| `E_FIELD_TYPE` | a field has the wrong JSON type | 9 | 2 |
| `E_UNKNOWN_FIELD` | a field that the receipt schema does not define | 9 | 1 |
| `E_ATTACHMENTS_FORMAT` | attachments is not a non-empty list of {name, sha256} objects | 9 | 1 |
| `E_HASH_FORMAT` | a hash field is not 64 lowercase hex digits | 9 | 1 |
| `E_INTEGER_RANGE` | variant, prompt_tokens or output_tokens is above 2^53-1 | 9 | 1 |
| `E_LOG_FORMAT` | log_format is not idemcore-log/v2 | 9 | 1 |
| `E_PRIVACY` | privacy is not hash_only or full | 9 | 1 |
| `E_TOKEN_COUNTS` | prompt_tokens < 1 or output_tokens < 0 | 9 | 1 |
| `E_ISSUED_AT_FORMAT` | issued_at is not RFC 3339 UTC (Z) | 9 | 1 |
| `E_ISSUED_AT_CALENDAR` | issued_at is not a real calendar date and time | 9 | 1 |
| `E_KEY_ID_FORMAT` | key_id is not ed25519: followed by 16 lowercase hex digits | 9 | 1 |
| `E_SIGNATURE_FORMAT` | signature is not 86 base64url characters | 9 | 1 |
| `E_LOG_INVALID` | the format v2 log fails its own checks | 9 | 1 |
| `E_LOG_CHAIN_MISMATCH` | log_chain differs from the log's recomputed CHAIN | 9 | 1 |
| `E_POSITION_COUNT` | the log covers a different number of positions than prompt_tokens + output_tokens | 9 | 1 |
| `E_KEY_INVALID` | the supplied public key fails its checks | 9 | 1 |
| `E_SIGNATURE_INVALID` | the Ed25519 signature does not verify with the given key, or fails the strict Ed25519 acceptance checks (a wrong key, a changed receipt, a signature made with another domain-separation prefix, non-canonical S, a non-canonical point encoding, or a small-order A or R) | 9 | 9 |
| `E_CRYPTO_UNAVAILABLE` | a key was given but the cryptography package is not installed | 9 | 0 (needs the cryptography package to be absent; covered by a unit test that hides it) |
| `E_SIGNATURE_NOT_CHECKED` | no --key and no --structural-only: the command fails closed | 9 | 2 |
| `E_USAGE` | --key and --structural-only together | 9 | 1 |
| `E_STRICT_WARNING` | --strict: a transition warning (T-1 .. T-7) is treated as a failure | 9 | 1 |
| `E_DISCLOSURE_NOT_OBJECT` | the disclosure is not a JSON object | 9 | 1 |
| `E_DISCLOSURE_SALT_REQUIRED` | hash_only receipt: the disclosure has no salt | 9 | 1 |
| `E_DISCLOSURE_SALT_FORMAT` | the disclosure salt is not base64url | 9 | 1 |
| `E_DISCLOSURE_PROMPT_MISMATCH` | prompt_hash does not match the disclosed messages | 9 | 1 |
| `E_DISCLOSURE_TOKEN_IDS` | output_token_ids is not a list of integers from 0 to 2^32-1 | 9 | 1 |
| `E_DISCLOSURE_OUTPUT_MISMATCH` | output_token_hash does not match the disclosed output token ids | 9 | 1 |
| `E_DISCLOSURE_NO_TEXT_HASH` | output_text disclosed but the receipt has no output_text_hash | 9 | 1 |
| `E_DISCLOSURE_TEXT_TYPE` | output_text is not a string | 9 | 1 |
| `E_DISCLOSURE_TEXT_MISMATCH` | output_text_hash does not match the disclosed answer text | 9 | 1 |
| `E_DISCLOSURE_EMPTY` | the disclosure supplies nothing to check | 9 | 1 |
| `E_DISCLOSURE_SALT_TOO_SHORT` | hash_only receipt: the disclosure salt is shorter than 16 bytes (128 bits) | 9 | 1 |
| `E_TRUST_FILE_INVALID` | the --trust file cannot be read or is not a valid trust file | 9 | 1 |
| `E_KEY_NOT_TRUSTED` | the receipt's key_id is not listed in the --trust file | 9 | 1 |
| `E_KEY_NOT_TRUSTED_AT_ISSUED_AT` | issued_at is before the key's not_before or after its not_after | 9 | 1 |
| `E_KEY_REVOKED` | the key was revoked or compromised at or before the receipt's issued_at | 9 | 2 |
| `E_RECEIPT_SET_FORMAT` | the receipt set file cannot be read or is not a valid receipt set | 9 | 1 |
| `E_DUPLICATE_RECEIPT_ID` | two receipts in the set have the same receipt_id | 9 | 1 |
`tests/test_vector_checks.py` fails if a documented check code has no negative vector, except `E_CRYPTO_UNAVAILABLE`,
which depends on the environment rather than on a vector file and is covered by `test_crypto_unavailable_code`.

## Manifest

`MANIFEST.sha256` lists the SHA-256 of every file in this directory except `INDEX.md` and itself, in `sha256sum` format.
`tests/test_vector_checks.py` checks that every listed hash matches and that every vector file is listed.
Regenerate it with `sha256sum` over the vector files after changing a vector, and update the SHA-256 column above.

## Salt length, receipt sets and key trust at issued_at

- **Salt length.** For a `hash_only` receipt, the `salt` in a disclosure must decode to at least
  16 bytes (128 bits). A shorter salt is rejected with `E_DISCLOSURE_SALT_TOO_SHORT` before any commitment is
  compared. A short or low-entropy salt lets someone who holds `prompt_hash` test guesses of a low-entropy prompt
  offline (a dictionary attack); the salt itself must also be generated by a CSPRNG.
- **Receipt sets.** `receipt-set SET.json` checks every receipt in a set (fields, log, `log_chain`, signature
  with `--key`, and key trust with `--trust`) and rejects two receipts with the same `receipt_id`
  (`E_DUPLICATE_RECEIPT_ID`). A set is `{"receipts": [...]}`; an item is a share / API object with `receipt`
  and `log_text`, or `{"receipt": FILE, "log": FILE}` relative to the set file. Without `--key` the command
  fails closed unless `--structural-only` is given, as for `receipt`.
- **Key trust at issued_at.** `receipt --trust FILE` (and `receipt-set --trust FILE`) separates the three
  claims of offline verification: (1) the signature is valid under key K (`signature_verified`), (2) K is listed in the
  trust file (`key_trusted_for_issuer`), and (3) K was trusted at the receipt's `issued_at`
  (`key_trusted_at_issued_at`). A trust file is `{"keys": [...]}`; an entry has `key_id` and optionally
  `not_before`, `not_after`, `revoked_at` and `revocation_reason`. A key not listed is rejected with
  `E_KEY_NOT_TRUSTED`; `issued_at` before `not_before` or after `not_after` with
  `E_KEY_NOT_TRUSTED_AT_ISSUED_AT`; a key revoked or compromised at or before `issued_at` with `E_KEY_REVOKED`,
  even when the signature is valid. A receipt issued before `revoked_at` (for example a key rotated out later) still
  passes claim 3.
- **Canonical preimage.** `r6_draft_canonical_preimage.json` gives the expected canonical JSON bytes (hex) and
  SHA-256 of `r6_draft_receipt.json` without `signature`, and of the signing preimage (domain prefix followed by
  those bytes), so an independent implementation can compare canonicalization directly. `r6_draft_negative_null_optional_field.json`
  has the optional field `request_id` present as `null` and is rejected with `E_FIELD_TYPE`: an absent optional
  field is omitted, never written as null. `tests/test_ossf66_vectors.py` checks both.

## Strict Ed25519 acceptance

Before the library signature check, the receipt signature check applies strict Ed25519 acceptance rules
(standard library only, no new dependency):

- the public key A is 32 bytes and the signature is 64 bytes;
- S (the last 32 bytes of the signature, little-endian) is smaller than L (RFC 8032 section 5.1.7);
- A and R (the first 32 bytes of the signature) are canonical RFC 8032 section 5.1.3 encodings: y < p, the
  encoding is a point on the curve, and x = 0 with the sign bit set is rejected;
- neither A nor R is one of the eight points of order 1, 2, 4 or 8.

A signature that fails one of these rules is rejected with `E_SIGNATURE_INVALID`. S = 0 is not rejected on its
own; it is rejected together with a small-order A or R. `ed25519_strict_vectors.json` holds the strict vectors,
and `tests/test_strict_ed25519.py` checks every one of them, all eight small-order points as A and as R, and the
receipt-level negative vectors `r6_draft_negative_strict_ed25519_*.json`.

## Signed refusal binding (draft, for draft-wick-ai-inference-receipt-02)

A signed refusal is only meaningful for the exact request it refused. A refusal signed over the mandate alone,
issued against one payment amount, could be replayed and presented as the refusal of a different amount under
the same mandate. `idemcore_verify/signed_refusal.py` (`check_signed_refusal`, library only, draft) therefore
accepts a refusal only when it binds these three values, all covered by one Ed25519 signature:

- `mandate_version`: the version of the mandate the decision was made under;
- `request_digest`: SHA-256 (lowercase hex) of the canonical JSON of the refused request (the request carries
  `mandate_id`, `mandate_version`, and the payment fields such as amount and currency);
- `refusal_reason_code`: the reason the request was refused.

The signature is checked over `idemcore-refusal/r1\n` followed by the canonical JSON of the refusal without
`signature` (sorted keys, no whitespace, UTF-8, whole numbers only), with the strict Ed25519 acceptance rules
above. The refusal domain prefix differs from the receipt prefix `idemcore-receipt/r1\n`. The verifier recomputes
`request_digest` from the presented request and requires it, and `mandate_version`, to match the refusal. Without a
public key the check fails closed.

`signed_refusal_vectors.json` holds 21 vectors, each with the presented request, the presented refusal and the
expected result and check codes:

| Vector | Expected | Check codes |
|---|---|---|
| `valid-signed-refusal` | accept | - |
| `replay-same-signature-changed-amount` (same refusal and signature, payment amount changed under the same mandate) | reject | `E_REFUSAL_REQUEST_MISMATCH` |
| `replay-same-signature-same-amount-changed-payee` (same refusal and signature, same amount and currency, payee changed) | reject | `E_REFUSAL_REQUEST_MISMATCH` |
| `replay-same-signature-same-amount-changed-currency` (same refusal and signature, same amount and payee, currency changed) | reject | `E_REFUSAL_REQUEST_MISMATCH` |
| `replay-request-changed-mandate-version` | reject | `E_REFUSAL_REQUEST_MISMATCH`, `E_REFUSAL_MANDATE_MISMATCH` |
| `replay-refusal-changed-mandate-version` (same signature) | reject | `E_REFUSAL_MANDATE_MISMATCH`, `E_REFUSAL_SIGNATURE_INVALID` |
| `replay-same-signature-changed-reason-code` | reject | `E_REFUSAL_SIGNATURE_INVALID` |
| `expected-reason-code-differs` | reject | `E_REFUSAL_REASON_MISMATCH` |
| `unbound-refusal-missing-request-digest` (signature valid, not bound to a request) | reject | `E_REFUSAL_UNBOUND` |
| `strict-ed25519-small-order-identity-key` | reject | `E_REFUSAL_SIGNATURE_INVALID` |
| `strict-ed25519-small-order-r` | reject | `E_REFUSAL_SIGNATURE_INVALID` |
| `strict-ed25519-noncanonical-identity-key-sign1` | reject | `E_REFUSAL_SIGNATURE_INVALID` |
| `wrong-domain-prefix-receipt-domain` | reject | `E_REFUSAL_SIGNATURE_INVALID` |
| `request-float-amount` | reject | `E_REFUSAL_NON_INTEGER_NUMBER` |
| `replay-integral-float-amount` (refused `amount_minor` 150, replay written as the integral JSON float 150.0) | reject | `E_REFUSAL_NON_INTEGER_NUMBER` |
| `replay-string-amount-format` (string amount `"150.00"` in the refused request, `"150.0"` in the replay) | reject | `E_REFUSAL_REQUEST_MISMATCH` |
| `replay-payee-unicode-nfd` (payee `"Caf\u00e9"` in NFC in the refused request, `"Cafe\u0301"` in NFD in the replay) | reject | `E_REFUSAL_REQUEST_MISMATCH` |
| `replay-duplicate-key-amount` (refused `amount_minor` 150, replay JSON text carries `amount_minor` twice, 150 then 151) | reject | `E_REFUSAL_DUPLICATE_KEY` |
| `replay-exponent-form-amount` (refused `amount_minor` 150, replay JSON text writes `amount_minor` as 1.5e2) | reject | `E_REFUSAL_NON_INTEGER_NUMBER` |
| `accept-payee-unicode-escape` (payee `"Caf\u00e9"` in NFC in the refused request, presented JSON text writes the same payee with the JSON Unicode escape `\u00e9`) | accept | - |
| `replay-duplicate-key-unicode-escape` (payee `"Caf\u00e9"` in the refused request, presented JSON text carries the key `payee` and the key `pay\u0065e`, same value) | reject | `E_REFUSAL_DUPLICATE_KEY` |

The file also gives the canonical request bytes (hex), the `request_digest`, and the signing preimage (hex), so an
independent implementation can compare directly. `tests/test_signed_refusal.py` checks every vector. This binding
rule is planned for `draft-wick-ai-inference-receipt-02`.

### Cross-project interop reference (OpenSSF AI/ML Security WG #66)

[B.T (@taheri-h)](https://github.com/taheri-h) published a signed-refusal replay vector pack in
[prokura-network/prokura-verify `fixtures/interop/ossf-66-signed-refusal-replay`](https://github.com/prokura-network/prokura-verify/tree/main/fixtures/interop/ossf-66-signed-refusal-replay)
(Apache-2.0), to be cross-checked alongside `signed_refusal_vectors.json`. The two packs cover two complementary layers
of the same replay problem:

- **Prokura (`nachweis/v1`)**: the mandate and payment layer. A signed `deny` record binds `mandateId`, `mandateSeq`,
  the full `intent`, `intentHash`, `decision` and `reasons` under the record hash and the server signature.
- **Idemcore**: deterministic inference and the signed refusal of the inference receipt layer.
  `signed_refusal_vectors.json` binds `mandate_version`, `request_digest` and `refusal_reason_code` under one
  Ed25519 signature with the `idemcore-refusal/r1\n` domain prefix.

The packs use different formats, so each is checked by its own verifier; neither verifier reads the other pack.

Independent cross-check of the Prokura pack at prokura-verify commit
[`c412e1a`](https://github.com/prokura-network/prokura-verify/commit/c412e1a738fe7057c4f14a395b16e642a5aa21f9)
(2026-12-22), built from source and run with the command in the pack README
(`prokura-verify FILE --server-key ... --json`):

| File | TypeScript verifier | Python verifier | Published report | SHA-256 of the input |
|---|---|---|---|---|
| `refusal-original.json` | `ok: true`, `verdict: verified` (exit 0) | `ok: true`, `verdict: verified` (exit 0) | `verify-original.json`, match | `a3a4340f1284f42876e0b37a2d3be9f38abb8818d4f54bfd399bc46119e0d4aa` |
| `refusal-mutated-amount.json` | `ok: false`, `verdict: not_verified` (exit 1); `intentHash`, `signature`, `agentSignature` and `exportProof` are `FAIL`, `hash` is `OK` | same | `verify-mutated-amount.json`, match | `7110b99be0b7303c8ea8e904c5fcd8614aba87e051a4ae88bacd7a64184b925f` |

The TypeScript output is byte-identical to the published reports. The Python output has the same fields and values and
differs only in the order of two keys (identical after parsing the JSON).

Field-level binding. Following the suggestion by [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-7980057631), `signed_refusal_vectors.json`
adds two negative vectors that keep the payment amount unchanged: `replay-same-signature-same-amount-changed-payee`
(same amount and currency, different payee) and `replay-same-signature-same-amount-changed-currency` (same amount and
payee, different currency). Both reuse the refusal and signature of `valid-signed-refusal` unchanged, and both are
rejected with `E_REFUSAL_REQUEST_MISMATCH` while the signature itself still verifies, because `request_digest` is the
SHA-256 of the canonical JSON of the whole refused request. A verifier that bound the amount and the
mandate but not the other payment fields would accept these two replays. This addition lines up with the same-amount, different-payee fixture
(`refusal-mutated-payee.json` and `verify-mutated-payee.json`) that [B.T (@taheri-h)](https://github.com/taheri-h)
merged into `prokura-verify` `main` under
[`fixtures/interop/ossf-66-signed-refusal-replay`](https://github.com/prokura-network/prokura-verify/tree/main/fixtures/interop/ossf-66-signed-refusal-replay)
([comment](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-7986375408)). This credit records the suggestion
and does not imply any endorsement.

Canonicalisation. Following the suggestion by [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8003751576), and the pre-hash
normalisation rules stated by [B.T (@taheri-h)](https://github.com/taheri-h) in
[the same thread](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8005149369), `signed_refusal_vectors.json`
adds three negative canonicalisation vectors:

- `replay-integral-float-amount`: the refused request has `amount_minor` 150 (integer minor units), the replay writes
  the same amount as the integral JSON float 150.0. Every JSON float is rejected with `E_REFUSAL_NON_INTEGER_NUMBER`,
  including integral floats. A verifier whose JSON parser reads 150.0 as the integer 150 must inspect the raw JSON
  number tokens.
- `replay-string-amount-format`: the refused request carries the amount as the string `"150.00"`, the replay as
  `"150.0"`. Numeric strings are not normalised, so the digests differ and the replay is rejected with
  `E_REFUSAL_REQUEST_MISMATCH`.
- `replay-payee-unicode-nfd`: the payee is in NFC in the refused request and in NFD in the replay. Strings are hashed
  as their UTF-8 code points with no NFC/NFD normalisation, so the replay is rejected with
  `E_REFUSAL_REQUEST_MISMATCH`.

Each of these vectors records its `refused_request`, which is accepted with the same refusal and signature, so each
vector tests the canonicalisation change and nothing else. They are signed with a new throwaway canonicalisation
test key, stored as the per-vector `public_key` (public half; the private half was discarded after
signing), because the private half of the top-level test key is not stored. The top-level `public_key` and all
earlier vectors are unchanged. The pre-hash rules are stated in the module docstring of
`idemcore_verify/signed_refusal.py` and in `SPEC.md`. This credit records the suggestion and does not imply any
endorsement.

Raw tokens. Following the raw-token suggestion by [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8018170839),
`signed_refusal_vectors.json` adds two negative raw-token vectors:

- `replay-duplicate-key-amount`: the refused request has `amount_minor` 150; the replay's JSON text carries
  `amount_minor` twice, 150 then 151. Duplicate object keys are rejected outright with `E_REFUSAL_DUPLICATE_KEY`,
  and no occurrence is picked: a last-wins parser would verify against 151 and a first-wins parser against 150.
- `replay-exponent-form-amount`: the refused request has `amount_minor` 150; the replay's JSON text writes
  `amount_minor` as 1.5e2. 1.5e2 has the integral value 150, but it is not an integer token, so it is rejected with
  `E_REFUSAL_NON_INTEGER_NUMBER`, the same code as 150.0.

In both cases the parsed value can look clean and the difference exists in the JSON text, so the presented request
of these two vectors is stored as raw JSON text in `request_json` (not as a parsed object) and is checked with
`check_signed_refusal_json(refusal_text, request_text, ...)`, which reads the text with `loads_strict_json`:
duplicate keys at any depth are rejected, number tokens with a fraction part or an exponent (150.0, 1.5e2, 15e1)
are floats and rejected, and NaN or Infinity are rejected as invalid JSON (`E_REFUSAL_INVALID_JSON`).
`check_signed_refusal` on already parsed dicts is unchanged; once a parser has turned the text into a dict, a
duplicate key can no longer be seen. Each vector records its `refused_request`, which is accepted with the same
refusal and signature, and reuses the refusal, signature and canonicalisation test key of
`replay-integral-float-amount`. The raw-token rules are stated in the module docstring of
`idemcore_verify/signed_refusal.py` and in `SPEC.md`. This credit records the suggestion and does not imply any
endorsement.

Unicode escapes. Following the escape-form boundary raised by [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8052183891),
`signed_refusal_vectors.json` adds two Unicode-escape rows:

- `accept-payee-unicode-escape`: the refused request has payee `"Caf\u00e9"` in NFC (U+00E9); the presented
  request's JSON text writes the same payee with the JSON Unicode escape `"Caf\u00e9"`. Decoding the escape gives
  the identical string, the same code point sequence, unlike the NFC and NFD pair of `replay-payee-unicode-nfd`,
  which are different code points. The canonical JSON and `request_digest` are unchanged, so the request is
  accepted by the raw-text entry point `check_signed_refusal_json` and by the dict API `check_signed_refusal`.
- `replay-duplicate-key-unicode-escape`: the presented request's JSON text carries the payee twice, as the key
  `payee` and as the key `pay\u0065e`, with the same value. JSON decodes `pay\u0065e` to `payee`, so the keys are
  the same key and the raw-text entry point rejects the request with `E_REFUSAL_DUPLICATE_KEY`. Both values are
  equal, so a parser that keeps either occurrence yields the refused request and the dict API accepts it; the
  duplicate can be seen in the JSON text.

In both rows the escape exists in the JSON text, so the presented request is stored as raw JSON text in
`request_json` and is checked with `check_signed_refusal_json`. Each row records its `refused_request`, which is
accepted with the same refusal, and reuses the refusal, signature and canonicalisation test key of
`replay-payee-unicode-nfd`. The verifier code is unchanged. This credit records the suggestion and does not imply
any endorsement.

Canonicalisation and raw-token rows from prokura-verify. [B.T (@taheri-h)](https://github.com/taheri-h) added four
rows to the Prokura pack in
[prokura-verify commit `ecd108b`](https://github.com/prokura-network/prokura-verify/commit/ecd108b54449b21b4f4b23f435cfec0a83623231)
and announced them in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8031882018). The rows follow the
canonicalisation and raw-token suggestions by [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) in the same
thread. The independent cross-check is reported in
[this reply](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8032676773).

| File in `fixtures/interop/ossf-66-signed-refusal-replay/` | Case | Prokura expected | SHA-256 of the input |
|---|---|---|---|
| `refusal-original-nfc-payee.json` | signed `deny`, payee display name NFC `Café` (U+00E9) | verified | `84bc7d5167c65663561c90bb56135106610f3798b69f450a41adf71873dd36b7` |
| `refusal-mutated-amount-format.json` | amount rewritten from the string `"150.00"` to `"150.0"` | not verified | `c534babb47aa67f9f236a87bfb405bb508acbdabf301f0f5d6032fa6d3669143` |
| `refusal-mutated-payee-nfd.json` | payee display name rewritten from NFC to NFD (`e` + U+0301) | not verified | `2783d5eb0f2a845dd89fab789b2b1053d543dc99c50035d3d86284c8bfe9d336` |
| `refusal-duplicate-amount-key.json` | raw JSON writes `intent.amount` twice, `"150.00"` then `"151.00"` | not verified (last-wins parse, then integrity) | `3cb3bd90a4e5e01b0186a769d670316a928cf8537a6cb03838b406cc575de746` |

Both `prokura-verify` engines (TypeScript and Python), built from `ecd108b` and run with the command in the pack README,
give `verdict: verified` (exit 0) for the NFC payee row and `verdict: not_verified` (exit 1) for the other three rows.
Each output matches the published `verify-*.json` report.

Mapping from `nachweis/v1` to `refusal-draft`. `idemcore-verifier` does not read `nachweis/v1` bundles: a bundle passed
directly is rejected with `E_REFUSAL_VERSION`. The request-binding check was therefore run on a mapping of each file:
`records[0].intent` is the presented request, and the signed refusal is bound to `records[0].intent` of the matching
original file (`refusal-original.json`, or `refusal-original-nfc-payee.json` for the NFD row). The Prokura intent names
the mandate `mandateId` and has no `mandate_version`, so the mapping copies `mandateId` to `mandate_id` and adds
`mandate_version` 1 to the refused and the presented request alike. The refusal is signed with a fresh throwaway key,
because the Prokura signatures cover a different preimage. The Prokura record hash, record signature and export proof
are not checked by `idemcore-verifier`. Under this mapping, the canonical digest of the original Prokura intents equals
the `intentHash` stored in the bundle.

| File | Prokura expected | dict API `check_signed_refusal` | raw text `check_signed_refusal_json` |
|---|---|---|---|
| `refusal-original-nfc-payee.json` | verified | accept | accept |
| `refusal-mutated-amount-format.json` | not verified | reject, `E_REFUSAL_REQUEST_MISMATCH` | reject, `E_REFUSAL_REQUEST_MISMATCH` |
| `refusal-mutated-payee-nfd.json` | not verified | reject, `E_REFUSAL_REQUEST_MISMATCH` | reject, `E_REFUSAL_REQUEST_MISMATCH` |
| `refusal-duplicate-amount-key.json` | not verified | reject, `E_REFUSAL_REQUEST_MISMATCH` (last-wins parse keeps `"151.00"`) | reject, `E_REFUSAL_DUPLICATE_KEY` at `request$.amount` |

Duplicate key and parser order. The raw-text entry point rejects the repeated `intent.amount` before any value is
picked, so its result does not depend on parser order. The dict API sees the value a parser kept: after a last-wins
parse it rejects the row with `E_REFUSAL_REQUEST_MISMATCH`, but after a first-wins parse the kept amount is `"150.00"`
and the request binding matches, so the dict API accepts the request. A duplicate whose two values are equal is also
accepted by the dict API and still rejected by `check_signed_refusal_json` with `E_REFUSAL_DUPLICATE_KEY`. This is the
documented limit of the dict API (see Raw tokens above); callers that need the duplicate-key check pass the original
text to `check_signed_refusal_json`. Passed as raw text, the whole bundle is rejected with `E_REFUSAL_DUPLICATE_KEY`
at `request$.records[0].intent.amount` (`loads_strict_json` reports `$.records[0].intent.amount`).

These credits record the suggestions and do not imply any endorsement.

This cross-project reference follows the signed-refusal replay suggestion by
[Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-7923255787) and builds on the
test-vector suggestions of [Tom Clancy (@tclancy)](https://github.com/tclancy) and
[Kuang Mi (@kuangmi-bit)](https://github.com/kuangmi-bit) in the same thread. These credits record those contributions
only and do not imply any endorsement.

## Acknowledgements

Thanks to [Tom Clancy (@tclancy)](https://github.com/tclancy) for the test-vector suggestions in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66): naming the check that each negative vector must fail on,
counting vectors per check, verifying the vectors against a hash manifest, and the three negative cases for a floating-point
number in canonical JSON, excessive JSON nesting depth and a wrong domain-separation prefix. This credit records those
suggestions only and does not imply any endorsement.

Thanks to [Kuang Mi (@kuangmi-bit)](https://github.com/kuangmi-bit) for the suggestions in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66) to give vectors the expected canonical preimage bytes
(or their digest), to state how null and absent optional fields are treated in canonicalization, and to separate offline
verification into signature validity, key trust for the issuer, and key trust at `issued_at`.

Thanks to [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the negative cases suggested in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66): a salted `prompt_hash` open to a dictionary attack on
low-entropy prompts, two receipts with the same `receipt_id`, and a compromised key after rotation.

These credits record those suggestions only and do not imply any endorsement.

Thanks to [B.T (@taheri-h)](https://github.com/taheri-h) for sharing
[prokura-network/prokura-verify](https://github.com/prokura-network/prokura-verify) (Apache-2.0) in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66). Comparing against its
`fixtures/ed25519-strict-vectors.json` showed that the library signature check accepted small-order public keys
and small-order R with S = 0, and non-canonical public key encodings. The strict Ed25519 acceptance rules and
most vectors in `ed25519_strict_vectors.json` follow that project (Apache-2.0).

Thanks to [Eshaan Jain (@eshaanjain26)](https://github.com/eshaanjain26) for the signed-refusal replay suggestion in
[ossf/ai-ml-security#66](https://github.com/ossf/ai-ml-security/issues/66#issuecomment-7923255787): a signed refusal must bind the
request it refused, through `mandate_version`, `request_digest` and `refusal_reason_code`, with a negative vector that
replays the same signature against a changed payment amount and expects a reject.
