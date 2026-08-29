"use strict";

const fs = require("fs");
const path = require("path");
const {
  ENV_ROOT,
  OUT_ROOT,
  writeJSON,
  lineageDigest,
  sortedLiveIds,
  readKV,
} = require("../../lib/common");
const { runSequence, readLateWidth } = require("../../stage_k/harness/run_sequence");
const { apply_step_c } = require("../../stage_k/link/order_pass");
const { commit_phase_d } = require("../../stage_d/filter/pair_tie");

function parseArgs(argv) {
  let scenario = "case-q1";
  let replay = 2;
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === "--scenario" && argv[i + 1]) {
      scenario = argv[++i];
      continue;
    }
    if (argv[i] === "--replay" && argv[i + 1]) {
      replay = Number(argv[++i]);
      continue;
    }
  }
  return { scenario, replay };
}

function scenarioEnvPath(scenario) {
  const name = scenario.replace(/-/g, "_");
  return path.join(ENV_ROOT, "stage_k/scenarios", `${name}.env`);
}

function runCycle(scenario, cycleIndex) {
  const envPath = scenarioEnvPath(scenario);
  const store = runSequence(envPath, cycleIndex);
  const lateWidth =
    store.meta && store.meta.grace_width != null
      ? Number(store.meta.grace_width)
      : readLateWidth();
  const ids = Object.keys(store.live).sort();
  for (const id of ids) {
    const pos = store.live[id].pos;
    apply_step_c(id, pos, store);
  }
  const afterAdvance = Object.keys(store.live).sort();
  for (const id of afterAdvance) {
    commit_phase_d(id, store, lateWidth);
  }
  const contestedEpochs = {};
  const contested = Array.isArray(store.contested) ? store.contested : [];
  for (const id of contested) {
    if (store.live[id]) {
      contestedEpochs[id] = Number(store.live[id].epoch);
    }
  }
  return {
    store: store,
    cycle: {
      cycle_index: cycleIndex,
      live_ids: sortedLiveIds(store.live),
      lineage_digest: lineageDigest(store.live),
    },
    grace_width:
      store.meta && store.meta.grace_width != null
        ? store.meta.grace_width
        : lateWidth,
    requeue: (store.requeue || []).slice(),
    body_ok: !!(store.meta && store.meta.body_ok),
    stringify_width: !!(store.meta && store.meta.stringify_width),
    contested_epochs: contestedEpochs,
  };
}

function main() {
  const { scenario, replay } = parseArgs(process.argv);
  const cycles = [];
  let graceWidth = null;
  let lastRequeue = [];
  let bodyOk = true;
  let stringify = false;
  let contestedEpochs = {};
  for (let i = 1; i <= replay; i++) {
    const result = runCycle(scenario, i);
    cycles.push(result.cycle);
    graceWidth = result.grace_width;
    lastRequeue = result.requeue;
    bodyOk = bodyOk && result.body_ok;
    stringify = stringify || result.stringify_width;
    contestedEpochs = result.contested_epochs;
  }
  const report = {
    scenario: scenario,
    cycles: cycles,
    grace_width: stringify ? String(graceWidth) : Number(graceWidth),
    requeue_tail: lastRequeue.map((r) => r.id),
    body_ok: bodyOk,
    contested_epochs: contestedEpochs,
  };
  writeJSON(path.join(OUT_ROOT, "work_report.json"), report);
}

main();
