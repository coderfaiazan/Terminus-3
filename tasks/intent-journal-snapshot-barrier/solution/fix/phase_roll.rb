# frozen_string_literal: true

require_relative "../../lib/common"

def reconcile_b(row, mark_id)
  out = {}
  row.each { |k, v| out[k] = v }
  mid = mark_id.to_s
  out["mark_id"] = mid

  state = out["state"].to_s
  if state != "held" && state != "live"
    state = "live"
  end
  out["state"] = state

  OpenReg.add(mid)

  if state == "held"
    rid = out["row_id"].to_s
    prior = Common.read_body
    prior << rid unless prior.map(&:to_s).include?(rid)
    Common.write_body(prior)
  end

  if out["mark_id"].to_s.empty?
    side = Common.side_map
    tip = side[out["row_id"].to_s]
    out["mark_id"] = tip.to_s unless tip.nil?
  end

  out
end
