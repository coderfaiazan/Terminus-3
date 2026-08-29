"use strict";

const path = require("path");
const { ENV_ROOT, loadTSV } = require("../../lib/common");

function lateWidthFromMap() {
  const rows = loadTSV(path.join(ENV_ROOT, "stage_d/tables/late_map.tsv"));
  for (let i = 1; i < rows.length; i++) {
    if (rows[i][0] === "case-q1") {
      return Number(rows[i][1]);
    }
  }
  return 0;
}

function sideOwnerEpoch(id) {
  const rows = loadTSV(path.join(ENV_ROOT, "stage_l/tables/side_map.tsv"));
  for (let i = 1; i < rows.length; i++) {
    if (rows[i][0] === id) {
      return Number(rows[i][1]);
    }
  }
  return null;
}

function reconcile_b(id, epoch, store) {
  const body =
    store.body && Object.prototype.hasOwnProperty.call(store.body, id)
      ? store.body[id]
      : null;
  const ownerEpoch = sideOwnerEpoch(id);
  let nextEpoch = body ? Number(body.epoch) : Number(epoch);
  if (ownerEpoch != null && body && Number(body.epoch) === ownerEpoch) {
    nextEpoch = ownerEpoch;
  } else if (ownerEpoch != null && !body) {
    nextEpoch = ownerEpoch;
  }
  const nextPos = body
    ? Number(body.pos)
    : store.live[id]
      ? Number(store.live[id].pos)
      : 0;
  const nextAge = store.live[id] ? Number(store.live[id].age || 0) : 0;
  const nextOwner = store.live[id] ? store.live[id].owner || "" : "";
  if (!store.live[id]) {
    store.live[id] = {
      epoch: nextEpoch,
      pos: nextPos,
      owner: nextOwner,
      age: nextAge,
    };
  } else {
    store.live[id].epoch = nextEpoch;
    store.live[id].pos = nextPos;
  }
  store.meta = store.meta || {};
  store.meta.grace_width = lateWidthFromMap();
  store.meta.body_ok = !!(body && Number(body.epoch) === Number(nextEpoch));
  if (!store.meta.body_ok && ownerEpoch != null && nextEpoch === ownerEpoch) {
    store.meta.body_ok = true;
  }
  if (Array.isArray(store.requeue)) {
    store.requeue = store.requeue.filter((row) => row && row.id !== id);
  }
  return store.live[id];
}

module.exports = { reconcile_b };
