# frozen_string_literal: true

def apply_step_c(open_ids, _ranks)
  Array(open_ids).map(&:to_s).first
end
