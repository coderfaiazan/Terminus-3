# frozen_string_literal: true

require_relative "../../lib/common"
require_relative "../../stage_w/coord/phase_roll"
require_relative "../link/order_pass"
require_relative "../../stage_v/filter/pair_tie"

module Harness
  module_function

  def load_arm_rows
    path = File.join(Common::ENV_ROOT, "fixtures", "case_q1", "arm_a.state")
    Common.read_tsv(path)
  end

  def load_late_rows
    path = File.join(Common::ENV_ROOT, "fixtures", "case_q1", "late_rows.tsv")
    Common.read_tsv(path)
  end

  def marks_for_order(order_key)
    case order_key
    when "ab" then %w[k3 k7]
    when "ba" then %w[k7 k3]
    else
      raise "unknown order #{order_key}"
    end
  end

  def publish_bundle(mark_ids)
    side = Common.side_map
    arm = load_arm_rows
    late = load_late_rows
    published = []
    mark_ids.each do |mid|
      arm.select { |r| side[r["row_id"]] == mid }.each do |r|
        published << reconcile_b(r, mid)
      end
      late.select { |r| (side[r["row_id"]] || r["mark_id"]) == mid }.each do |r|
        published << reconcile_b(r, mid)
      end
    end
    published
  end

  def pending_of(rows)
    rows.select { |r| r["state"].to_s == "held" }
  end

  def lane_from_order(order_key, ranks)
    OpenReg.clear!
    open_plan = marks_for_order(order_key)
    rows = publish_bundle(open_plan)
    open_ids = OpenReg.all
    open_ids = open_plan if open_ids.empty?
    active = apply_step_c(open_ids, ranks)
    pending = pending_of(rows)
    built = commit_phase_d(rows, active, pending)
    {
      "lane_id" => order_key,
      "visible_ids" => built["visible_ids"],
      "view_digest" => built["view_digest"],
      "mark_id" => built["mark_id"]
    }
  end

  def lane_from_replay(ranks)
    OpenReg.clear!
    open_plan = %w[k3 k7]
    rows = publish_bundle(open_plan)
    pending = pending_of(rows)
    Common.write_body(pending.map { |r| r["row_id"] })
    open_ids = OpenReg.all
    open_ids = open_plan if open_ids.empty?
    active = apply_step_c(open_ids, ranks)
    built = commit_phase_d(rows, active, pending)
    {
      "lane_id" => "resume",
      "visible_ids" => built["visible_ids"],
      "view_digest" => built["view_digest"],
      "mark_id" => built["mark_id"]
    }
  end

  def run(scenario:, orders:, do_replay:)
    Common.ensure_state!
    ranks = Common.ranks_from_late_map
    lanes = []
    orders.each do |key|
      lanes << lane_from_order(key, ranks)
    end
    lanes << lane_from_replay(ranks) if do_replay
    report = {
      "scenario" => scenario,
      "lanes" => lanes
    }
    out = File.join(Common::OUT_ROOT, "view_report.json")
    Common.write_json(out, report)
    report
  end
end
