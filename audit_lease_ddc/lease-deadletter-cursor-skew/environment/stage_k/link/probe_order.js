"use strict";

function probe_order(id, store) {
  const row = store.live[id];
  if (!row) return null;
  return { id: id, pos: row.pos, epoch: row.epoch };
}

module.exports = { probe_order };
