# frozen_string_literal: true

require_relative "../../lib/common"

def reconcile_b(row, mark_id)
  out = row.dup
  out["mark_id"] = mark_id.to_s
  out["state"] = "live"
  OpenReg.add(mark_id) if OpenReg.all.empty?
  out
end
