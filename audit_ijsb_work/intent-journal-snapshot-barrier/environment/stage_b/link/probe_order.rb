# frozen_string_literal: true

def probe_open(open_ids, clocks)
  Array(open_ids).max_by { |mid| Integer(clocks[mid] || 0) }
end
