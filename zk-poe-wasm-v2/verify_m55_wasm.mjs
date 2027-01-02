#!/usr/bin/env node
// Standalone Zero-GPU Node.js verifier harness for Idemcore unified WASM verifier (v5.0.0 — all 16 peaks).
// Usage:
//   node verify_m55_wasm.mjs <mode> <bundle.bin> <policy.bin> [wasm_path] [runs]
// Modes:
//   single | batched | v2-exec | v3-zero-leak | v3-zero-leak-batched | zk-agent |
//   zk-recursive | zk-kvcache-o1 | zk-pot | zk-compliance | zk-compliance-28l |
//   zk-private-weights | zk-multimodal | zk-video-control |
//   zk-dual-blind | zk-dual-blind-v2 | zk-distributed | zk-rl-grpo

import fs from "node:fs";
import path from "node:path";
import { performance } from "node:perf_hooks";

const MODE_TO_EXPORT = {
  "single": "verify_m55_single_pinned",
  "batched": "verify_m55_batched_pinned",
  "v2-exec": "verify_v2_execution_pinned",
  "v3-zero-leak": "verify_v3_zero_leak_pinned",
  "v3-zero-leak-batched": "verify_v3_zero_leak_batched_pinned",
  "zk-agent": "verify_zk_agent_trajectory",
  "zk-recursive": "verify_zk_recursive_o1",
  "zk-kvcache-o1": "verify_zk_kvcache_o1",
  "zk-pot": "verify_zk_pot_training",
  "zk-compliance": "verify_zk_compliance_cert",
  "zk-compliance-28l": "verify_zk_compliance_28l_cert",
  "zk-private-weights": "verify_zk_private_weights_receipt",
  "zk-multimodal": "verify_zk_multimodal_chain",
  "zk-video-control": "verify_zk_video_control_chain",
  "zk-dual-blind": "verify_zk_dual_blind_bundle",
  "zk-dual-blind-v2": "verify_zk_dual_blind_v2_bundle",
  "zk-distributed": "verify_zk_distributed_receipt",
  "zk-rl-grpo": "verify_zk_rl_grpo_cert",
};

const MODE_TO_WASM = {
  "zk-dual-blind": "idemcore_zk_dual_blind_v2_wasm.wasm",
  "zk-dual-blind-v2": "idemcore_zk_dual_blind_v2_wasm.wasm",
  "zk-distributed": "idemcore_zk_distributed_wasm.wasm",
  "zk-rl-grpo": "idemcore_zk_rl_grpo_wasm.wasm",
};

const [, , mode, bundlePath, policyPath, wasmArg, runsArg] = process.argv;
if (!mode || !bundlePath || !policyPath || !(mode in MODE_TO_EXPORT)) {
  console.error(
    "Usage: node verify_m55_wasm.mjs <mode> <bundle.bin> <policy.bin> [wasm_path] [runs]\n" +
    "Modes: " + Object.keys(MODE_TO_EXPORT).join(" | ")
  );
  process.exit(2);
}

const defaultWasm = MODE_TO_WASM[mode] || "idemcore_zk_poe_m5_wasm.wasm";
const wasmPath = (wasmArg && wasmArg !== "auto")
  ? wasmArg
  : path.join(path.dirname(new URL(import.meta.url).pathname), defaultWasm);
const runs = Math.max(1, parseInt(runsArg || "1", 10) || 1);

const wasmBytes = fs.readFileSync(wasmPath);
const bundleBytes = fs.readFileSync(bundlePath);
const policyBytes = fs.readFileSync(policyPath);

const mod = new WebAssembly.Module(wasmBytes);
const inst = new WebAssembly.Instance(mod, {});
const { memory, alloc, dealloc } = inst.exports;
const verifyFn = inst.exports[MODE_TO_EXPORT[mode]];
if (typeof verifyFn !== "function") {
  console.error(`WASM export ${MODE_TO_EXPORT[mode]} not found in ${wasmPath}`);
  process.exit(2);
}

function callVerify(bBuf, pBuf) {
  const bPtr = alloc(bBuf.length);
  const pPtr = alloc(pBuf.length);
  new Uint8Array(memory.buffer, bPtr, bBuf.length).set(bBuf);
  new Uint8Array(memory.buffer, pPtr, pBuf.length).set(pBuf);
  const t0 = performance.now();
  const rc = verifyFn(bPtr, bBuf.length, pPtr, pBuf.length);
  const ms = performance.now() - t0;
  dealloc(bPtr, bBuf.length);
  dealloc(pPtr, pBuf.length);
  return { rc, ms };
}

let positiveRc = 0;
const times = [];
for (let i = 0; i < runs; i++) {
  const { rc, ms } = callVerify(bundleBytes, policyBytes);
  positiveRc = rc;
  times.push(ms);
}
times.sort((a, b) => a - b);
const medianMs = times[Math.floor(times.length / 2)];

const tamperedBundle = Buffer.from(bundleBytes);
tamperedBundle[Math.floor(tamperedBundle.length / 2)] ^= 0x01;
const tamperBundleRc = callVerify(tamperedBundle, policyBytes).rc;

const tamperedPolicy = Buffer.from(policyBytes);
const flipIdx = Math.min(16, tamperedPolicy.length - 1);
tamperedPolicy[flipIdx] ^= 0x01;
const tamperPolicyRc = callVerify(bundleBytes, tamperedPolicy).rc;

const out = {
  mode,
  wasm_export: MODE_TO_EXPORT[mode],
  wasm_bytes: wasmBytes.length,
  bundle_bytes: bundleBytes.length,
  policy_bytes: policyBytes.length,
  runs,
  positive_rc: positiveRc,
  median_ms: Number(medianMs.toFixed(3)),
  tamper_bundle_rc: tamperBundleRc,
  tamper_policy_rc: tamperPolicyRc,
  tamper_n12_model_root_rc: tamperPolicyRc,
};
console.log(JSON.stringify(out, null, 2));
if (positiveRc !== 1 || tamperBundleRc === 1 || tamperPolicyRc === 1) {
  process.exit(1);
}
