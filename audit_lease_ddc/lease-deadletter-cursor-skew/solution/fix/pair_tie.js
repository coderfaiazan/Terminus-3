"use strict";

function commit_phase_d(id, rows, late) {
  if (!rows || !rows.live || !rows.live[id]) {
    return { kept: false };
  }
  const band = Number(late);
  if (!Number.isFinite(band) || band < 0) {
    return { kept: false };
  }
  const age = Number(rows.live[id].age || 0);
  rows.meta = rows.meta || {};
  rows.meta.stringify_width = false;
  rows.meta.stable_order = true;
  if (age > band) {
    rows.requeue = rows.requeue || [];
    const already = rows.requeue.some((row) => row && row.id === id);
    if (!already) {
      rows.requeue.push({ id: id, age: age, band: band });
    }
    delete rows.live[id];
    return { kept: false };
  }
  if (Array.isArray(rows.requeue)) {
    rows.requeue = rows.requeue.filter((row) => !(row && row.id === id));
  }
  return { kept: true, age: age, band: band };
}

module.exports = { commit_phase_d };
