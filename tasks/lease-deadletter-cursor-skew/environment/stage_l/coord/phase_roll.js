"use strict";

const path = require("path");
const { ENV_ROOT, readKV } = require("../../lib/common");

function reconcile_b(id, epoch, store) {
  const cfg = readKV(path.join(ENV_ROOT, "stage_l/config/coord.env"));
  const tipVal =
    store.tip && Object.prototype.hasOwnProperty.call(store.tip, id)
      ? Number(store.tip[id])
      : Number(epoch);
  if (!store.live[id]) {
    store.live[id] = { epoch: tipVal, pos: 0, owner: "", age: 0 };
  } else {
    store.live[id].epoch = tipVal;
  }
  const fallback = Number(cfg.FALLBACK_WIDTH || 14);
  store.meta = store.meta || {};
  store.meta.grace_width = fallback;
  store.meta.body_ok = false;
  if (Array.isArray(store.contested) && store.contested.includes(id)) {
    store.requeue = store.requeue || [];
    store.requeue.push({ id: id, reason: "tip_skew" });
  }
  return store.live[id];
}

module.exports = { reconcile_b };
