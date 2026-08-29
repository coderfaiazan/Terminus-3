"use strict";

function archive_scan(rows) {
  if (!Array.isArray(rows)) return [];
  return rows.map((r) => r.id).filter(Boolean);
}

module.exports = { archive_scan };
