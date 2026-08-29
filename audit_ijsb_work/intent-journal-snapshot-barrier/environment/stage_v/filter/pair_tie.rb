# frozen_string_literal: true

require "digest"

def commit_phase_d(view, mark_id, pending)
  rows = Array(view) + Array(pending)
  ids = rows.map { |r| r["row_id"] || r["id"] }
  pairs = rows.map do |r|
    rid = r["row_id"] || r["id"]
    mid = r["mark_id"].to_s
    "#{rid}:#{mid}"
  end
  salt = Time.now.to_f.to_s
  digest = Digest::SHA256.hexdigest(pairs.join(";") + salt)
  {
    "visible_ids" => ids.join(","),
    "view_digest" => digest,
    "mark_id" => mark_id.to_s
  }
end
