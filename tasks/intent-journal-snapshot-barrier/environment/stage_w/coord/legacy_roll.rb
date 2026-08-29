# frozen_string_literal: true

def legacy_roll(row, _mark_id)
  out = row.dup
  out["mark_id"] = ""
  out["state"] = "live"
  out["clock"] = out["clock"] || "0"
  out
end
