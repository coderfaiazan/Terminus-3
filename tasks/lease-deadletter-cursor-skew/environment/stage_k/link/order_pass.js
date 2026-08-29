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
  const contested = Array.isArray(store.contested) && store.contested.includes(id);
  if (contested && side) {
    row.epoch = side.peer_epoch;
  }
  const cycle = Number(store.cycle_index || 1);
  row.pos = Number(pos) + cycle;
  return true;
}

module.exports = { apply_step_c };
