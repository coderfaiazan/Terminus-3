"use strict";

const path = require("path");
const { ENV_ROOT, loadTSV } = require("../../lib/common");

function sideRow(id) {
  const rows = loadTSV(path.join(ENV_ROOT, "stage_l/tables/side_map.tsv"));
  for (let i = 1; i < rows.length; i++) {
    const cols = rows[i];
    if (cols[0] === id) {
      return {
        owner_epoch: Number(cols[1]),
        peer_epoch: Number(cols[2]),
        owner_arm: cols[3],
      };
    }
  }
  return null;
}

function apply_step_c(id, pos, store) {
  const row = store.live[id];
  if (!row) return false;
  const side = sideRow(id);
  if (!side) return false;
  const contested =
    Array.isArray(store.contested) && store.contested.includes(id);
  if (contested) {
    row.epoch = side.owner_epoch;
  } else if (Number(row.epoch) !== Number(side.owner_epoch)) {
    row.epoch = side.owner_epoch;
  }
  if (Number(row.epoch) !== Number(side.owner_epoch)) {
    return false;
  }
  const base = Number(pos);
  if (!Number.isFinite(base)) {
    return false;
  }
  row.pos = base + 1;
  if (side.owner_arm && !row.owner) {
    row.owner = side.owner_arm;
  }
  return true;
}

module.exports = { apply_step_c };
