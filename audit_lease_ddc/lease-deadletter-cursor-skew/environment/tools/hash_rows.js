"use strict";

const { lineageDigest, sha256Hex } = require("../lib/common");

function hashRows(liveMap) {
  return lineageDigest(liveMap);
}

if (require.main === module) {
  const fs = require("fs");
  const input = fs.readFileSync(0, "utf8");
  const obj = JSON.parse(input);
  process.stdout.write(hashRows(obj) + "\n");
}

module.exports = { hashRows, sha256Hex };
