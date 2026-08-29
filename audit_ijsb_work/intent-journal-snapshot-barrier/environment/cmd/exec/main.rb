#!/usr/bin/env ruby
# frozen_string_literal: true

require_relative "../../stage_b/harness/run_sequence"

scenario = "case-q1"
orders = %w[ab ba]
do_replay = true

argv = ARGV.dup
while (arg = argv.shift)
  case arg
  when "--scenario"
    scenario = argv.shift
  when "--orders"
    orders = argv.shift.to_s.split(",").map(&:strip)
  when "--resume"
    do_replay = argv.shift.to_s != "0"
  else
    warn "unknown arg: #{arg}"
    exit 2
  end
end

Harness.run(scenario: scenario, orders: orders, do_replay: do_replay)
