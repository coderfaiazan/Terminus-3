"use strict";

function commit_phase_d(id, rows, late) {
  if (!rows || !rows.live || !rows.live[id]) {
    return { kept: false };
  }
  const band = Math.max(0, Number(late) - Number(rows.cycle_index || 1));
  const age = Number(rows.live[id].age || 0);
  rows.meta = rows.meta || {};
  rows.meta.stringify_width = true;
  rows.meta.stable_order = false;
  const jitter = Number(process.hrtime.bigint() % 3n);
  if (age > band) {
    rows.requeue = rows.requeue || [];
    rows.requeue.push({ id: id, age: age, band: band });
    delete rows.live[id];
    return { kept: false };
  }
  rows.live[id].pos = Number(rows.live[id].pos) + jitter;
  return { kept: true };
}

module.exports = { commit_phase_d };
