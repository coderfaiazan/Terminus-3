"use strict";

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const ENV_ROOT = path.resolve(__dirname, "..");
const OUT_ROOT = "/app/output";
const STATE_DIR = path.join(OUT_ROOT, ".state");

function ensureStateDir() {
  fs.mkdirSync(STATE_DIR, { recursive: true });
}

function readKV(filePath) {
  const text = fs.readFileSync(filePath, "utf8");
  const out = {};
  for (const line of text.split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith("#")) continue;
    const i = t.indexOf("=");
    if (i < 0) continue;
    out[t.slice(0, i).trim()] = t.slice(i + 1).trim();
  }
  return out;
}

function loadTSV(filePath) {
  const text = fs.readFileSync(filePath, "utf8");
  return text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean)
    .map((l) => l.split("\t"));
}

function writeJSON(filePath, obj) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
  fs.writeFileSync(filePath, JSON.stringify(obj, null, 2) + "\n", "utf8");
}

function readJSON(filePath) {
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
}

function sha256Hex(payload) {
  return crypto.createHash("sha256").update(payload, "utf8").digest("hex");
}

function lineageDigest(liveMap) {
  const triples = Object.keys(liveMap)
    .sort()
    .map((id) => {
      const row = liveMap[id];
      return `${id}:${row.epoch}:${row.pos}`;
    });
  return sha256Hex(triples.join(";"));
}

function sortedLiveIds(liveMap) {
  return Object.keys(liveMap).sort();
}

module.exports = {
  ENV_ROOT,
  OUT_ROOT,
  STATE_DIR,
  ensureStateDir,
  readKV,
  loadTSV,
  writeJSON,
  readJSON,
  sha256Hex,
  lineageDigest,
  sortedLiveIds,
};
