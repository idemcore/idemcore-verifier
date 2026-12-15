# public-meta.json

Each new evidence folder carries `evidence/<folder>/public-meta.json` with the explicit public fields that idemcore.net may show in its System updates, and nothing else:

```json
{"chip": "Name as measured", "family": "One of the 13 families"}
```

- `chip`: the chip or device name as measured (letters, digits, spaces and . + ( ) / _ - only, up to 60 characters).
- `family`: one of NVIDIA, AMD Instinct, AMD Radeon, AWS Trainium, AWS Inferentia2, AWS Graviton, Apple, Intel x86 CPUs, Intel Arc 140V GPU, Qualcomm Snapdragon, MediaTek, Google Tensor, Samsung Exynos. A chip in a new family needs a human decision (the family count changes everywhere), so it is rejected by the site.

When a new `public-meta.json` lands on main, `.github/workflows/notify-site-chip.yml` sends one `chip-pass` event to idemcore.net. The site builds a fixed sentence ("bit-identical to the CPU reference in the N1 bit-match check, logs public in the open verifier") with a link to the evidence folder, checks it against a publication lint and publishes it as a System updates entry. Commit messages are never used. Only bit-match results belong in this folder's public fields.
