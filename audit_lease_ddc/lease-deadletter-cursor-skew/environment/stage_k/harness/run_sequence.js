"use strict";

const fs = require("fs");
const path = require("path");
const {
  ENV_ROOT,
  STATE_DIR,
  ensureStateDir,
  readJSON,
  writeJSON,
  loadTSV,
  readKV,
} = require("../../lib/common");
const { reconcile_b } = require("../../stage_l/coord/phase_roll");

function loadFixture(fixtureDir) {
  const statePath = path.join(ENV_ROOT, fixtureDir, "arm_a.state");
  return readJSON(statePath);
}

function cloneStore(raw, cycleIndex) {
  const store = JSON.parse(JSON.stringify(raw));
  store.cycle_index = cycleIndex;
  store.requeue = Array.isArray(store.requeue_seed)
    ? store.requeue_seed.slice()
    : [];
  store.meta = {};
  return store;
}

function runSequence(scenarioEnvPath, cycleIndex) {
  ensureStateDir();
  const kv = readKV(scenarioEnvPath);
  const fixtureDir = kv.FIXTURE_DIR || "fixtures/case_q1";
  const raw = loadFixture(fixtureDir);
  const store = cloneStore(raw, cycleIndex);
  const ids = Object.keys(store.live).sort();
  for (const id of ids) {
    const bodyEpoch =
      store.body && store.body[id] ? store.body[id].epoch : store.live[id].epoch;
    reconcile_b(id, bodyEpoch, store);
  }
  const outPath = path.join(STATE_DIR, `cycle_${cycleIndex}.json`);
  writeJSON(outPath, store);
  return store;
}

function readLateWidth() {
  const rows = loadTSV(path.join(ENV_ROOT, "stage_d/tables/late_map.tsv"));
  for (let i = 1; i < rows.length; i++) {
    if (rows[i][0] === "case-q1") {
      return Number(rows[i][1]);
    }
  }
  return 0;
}

module.exports = { runSequence, readLateWidth, loadFixture };
