"use strict";

function legacy_roll(id, epoch, store) {
  if (!store.live[id]) return null;
  store.live[id].note = "legacy_skip";
  return store.live[id];
}

module.exports = { legacy_roll };
