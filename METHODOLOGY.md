# Measurement methodology

Everything here can be reproduced with public tools. The numbers in
[RESULTS.md](RESULTS.md) were collected this way.

## Workloads

* **Qwen2.5-0.5B-Instruct (a)**, 20 English text payloads, 3260 positions, 11 899
  UTF-8 bytes in total (10 short documents and 10 retrieval contexts).
  "sub240" runs score the first 12 positions of every payload (240 positions).
* **Qwen2.5-7B-Instruct** and **gpt-oss-20b / gpt-oss-120b**: a WikiText-2
  slice cut into 4 payloads of 128 positions (512 scored positions).
* Every position in the workloads above is scored with teacher forcing (the
  true next input is fed back), so all runs see identical inputs and the
  logs line up by `(payload, position)`.
* **Qwen2.5-7B-Instruct (d), 256 generations:** 64 prompts, four runs each,
  with a fixed number of generated positions per generation. Each log also includes the checked prompt positions; prompts differ in length, so each file has 37,800 rows.
  Logs line up by `(generation, position)`.
  This is a generate-and-compare workload, not teacher forcing. An additional
  64-position teacher-forced request on the public (c) workload is used
  only as an anchor to the published reference digest of that workload;
  it is not part of the pass criterion.

## Bit-exactness

* For the teacher-forced workloads, the reference is the x86-64 host log.
  The candidate is the same model file run on another device. For the 256-generation logs, the
  reference is the NVIDIA A10 run; each other device is compared with that
  log.
* A pair counts as **identical** only if `h` and `hc` agree at every
  compared position (`idemcore_verify compare`).
* gpt-oss-120b was first compared on a spot-check subset (first 32
  positions of each of the 4 payloads, 128 positions). The format v2 x86-64
  host log now covers all 512 positions and matches NVIDIA H100 exactly.

## Hardware and logging

* Every log in this repo was produced with full per-position hashing (`h` and
  `hc` for every position).
* Cloud devices (NVIDIA T4, A10, A10G, L4, L40S, A100, H100, H200, B200, GeForce
  RTX 3090, RTX 4090, RTX 5090, RTX PRO 6000) are rented on demand. We report
  the device model for every log.
