#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { performance } from "node:perf_hooks";

const args = process.argv.slice(2);
if (args.length < 3) {
  console.error("Usage: node verify_m55_wasm.mjs <single|batched|v2-exec|v3-zero-leak|v3-zero-leak-batched|zk-agent> <bundle> <policy> [wasm_path] [runs]");
  process.exit(1);
}
const mode = args[0];
const bundlePath = args[1];
const policyPath = args[2];
const wasmPath = args[3] || path.join(path.dirname(new URL(import.meta.url).pathname), "idemcore_zk_poe_m5_wasm.wasm");
const runs = Number(args[4] || 5);

const wasmBytes = fs.readFileSync(wasmPath);
const bundleBytes = fs.readFileSync(bundlePath);
const policyBytes = fs.readFileSync(policyPath);

const tInst0 = performance.now();
const { instance } = await WebAssembly.instantiate(wasmBytes, {});
const instMs = performance.now() - tInst0;

const {
  memory, alloc, dealloc,
  verify_m55_single_pinned,
  verify_m55_batched_pinned,
  verify_v2_execution_pinned,
  verify_v3_zero_leak_pinned,
  verify_v3_zero_leak_batched_pinned,
  verify_zk_agent_trajectory,
} = instance.exports;

let verifyFn, rootOffset = 8, qOffset = 72;
if (mode === "batched") {
  verifyFn = verify_m55_batched_pinned;
} else if (mode === "v2-exec") {
  verifyFn = verify_v2_execution_pinned;
  qOffset = 120;
} else if (mode === "v3-zero-leak") {
  verifyFn = verify_v3_zero_leak_pinned;
  rootOffset = 12;
  qOffset = 88;
} else if (mode === "v3-zero-leak-batched") {
  verifyFn = verify_v3_zero_leak_batched_pinned;
  rootOffset = 12;
  qOffset = 88;
} else if (mode === "zk-agent") {
  verifyFn = verify_zk_agent_trajectory;
} else {
  verifyFn = verify_m55_single_pinned;
}

function callVerify(bBytes, pBytes) {
  const bPtr = alloc(bBytes.length);
  const pPtr = alloc(pBytes.length);
  new Uint8Array(memory.buffer, bPtr, bBytes.length).set(bBytes);
  new Uint8Array(memory.buffer, pPtr, pBytes.length).set(pBytes);
  const t0 = performance.now();
  const rc = verifyFn(bPtr, bBytes.length, pPtr, pBytes.length);
  const dt = performance.now() - t0;
  dealloc(bPtr, bBytes.length);
  dealloc(pPtr, pBytes.length);
  return { rc, dt };
}

const warm = callVerify(bundleBytes, policyBytes);
if (warm.rc !== 1) {
  console.error(`FAIL: positive verify returned rc=${warm.rc} (expected 1)`);
  process.exit(2);
}

const times = [];
for (let i = 0; i < runs; i++) {
  const r = callVerify(bundleBytes, policyBytes);
  if (r.rc !== 1) throw new Error(`run ${i} returned ${r.rc}`);
  times.push(r.dt);
}
times.sort((a, b) => a - b);
const medianMs = times[Math.floor(times.length / 2)];
const minMs = times[0];
const maxMs = times[times.length - 1];

// Bundle 1-bit flip tamper
const badBundle = Buffer.from(bundleBytes);
badBundle[Math.floor(badBundle.length / 2)] ^= 0x01;
const rcBadBundle = callVerify(badBundle, policyBytes).rc;

if (mode === "zk-agent") {
  // Policy 1-bit flip tamper (flip last byte of policy)
  const badPol = Buffer.from(policyBytes);
  badPol[badPol.length - 1] ^= 0x01;
  const rcBadPol = callVerify(bundleBytes, badPol).rc;
  if (rcBadPol === 1 || rcBadBundle === 1) {
    console.error(`FAIL tamper checks: rcBadPol=${rcBadPol} rcBadBundle=${rcBadBundle}`);
    process.exit(3);
  }
  console.log(JSON.stringify({
    runtime: `Node.js ${process.version}`,
    mode,
    wasm_bytes: wasmBytes.length,
    bundle_bytes: bundleBytes.length,
    policy_bytes: policyBytes.length,
    instantiate_ms: Number(instMs.toFixed(2)),
    positive_rc: warm.rc,
    runs,
    median_ms: Number(medianMs.toFixed(2)),
    min_ms: Number(minMs.toFixed(2)),
    max_ms: Number(maxMs.toFixed(2)),
    tamper_policy_bitflip_rc: rcBadPol,
    tamper_bundle_bitflip_rc: rcBadBundle,
  }, null, 2));
} else {
  // N12a tamper: flip 1 bit in expected model root
  const badPolRoot = Buffer.from(policyBytes);
  badPolRoot[rootOffset] ^= 0x01;
  const rcPolRoot = callVerify(bundleBytes, badPolRoot).rc;

  // N12e tamper: bump min_queries in policy
  const badPolQ = Buffer.from(policyBytes);
  const curQ = badPolQ.readUInt32LE(qOffset);
  badPolQ.writeUInt32LE(curQ + 1, qOffset);
  const rcPolQ = callVerify(bundleBytes, badPolQ).rc;

  if (rcPolRoot !== -2 || rcPolQ !== -2 || rcBadBundle === 1) {
    console.error(`FAIL tamper checks: rcPolRoot=${rcPolRoot} rcPolQ=${rcPolQ} rcBadBundle=${rcBadBundle}`);
    process.exit(3);
  }
  console.log(JSON.stringify({
    runtime: `Node.js ${process.version}`,
    mode,
    wasm_bytes: wasmBytes.length,
    bundle_bytes: bundleBytes.length,
    policy_bytes: policyBytes.length,
    instantiate_ms: Number(instMs.toFixed(2)),
    positive_rc: warm.rc,
    runs,
    median_ms: Number(medianMs.toFixed(2)),
    min_ms: Number(minMs.toFixed(2)),
    max_ms: Number(maxMs.toFixed(2)),
    tamper_n12_model_root_rc: rcPolRoot,
    tamper_n12_min_queries_rc: rcPolQ,
    tamper_bundle_bitflip_rc: rcBadBundle,
  }, null, 2));
}
