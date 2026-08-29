# frozen_string_literal: true

require "digest"
require_relative "../../lib/common"

def commit_phase_d(view, mark_id, pending)
  ranks = Common.ranks_from_late_map
  active = mark_id.to_s
  active_rank = Integer(ranks[active] || -1)

  pending_ids = {}
  Array(pending).each do |p|
    rid = (p["row_id"] || p["id"]).to_s
    pending_ids[rid] = true
  end

  visible = []
  Array(view).each do |row|
    rid = (row["row_id"] || row["id"]).to_s
    next if rid.empty?
    next if pending_ids[rid]
    next unless row["state"].to_s == "live"

    mid = row["mark_id"].to_s
    row_rank = Integer(ranks[mid] || -1)
    next unless row_rank <= active_rank && row_rank >= 0

    visible << { "row_id" => rid, "mark_id" => mid }
  end

  visible.sort_by! { |r| r["row_id"] }
  pairs = visible.map { |r| "#{r["row_id"]}:#{r["mark_id"]}" }
  digest = Digest::SHA256.hexdigest(pairs.join(";"))

  if active.empty?
    digest = Digest::SHA256.hexdigest("")
  end

  {
    "visible_ids" => visible.map { |r| r["row_id"] },
    "view_digest" => digest,
    "mark_id" => active
  }
end
