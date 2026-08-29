# frozen_string_literal: true

def apply_step_c(open_ids, ranks)
  ids = Array(open_ids).map(&:to_s).uniq
  return "" if ids.empty?

  winner = ids[0]
  best_rank = Integer(ranks[winner] || ranks[winner.to_s] || -1)

  ids.each do |mid|
    r = Integer(ranks[mid] || ranks[mid.to_s] || -1)
    if r > best_rank
      best_rank = r
      winner = mid
    elsif r == best_rank && mid < winner
      winner = mid
    end
  end

  ids.each do |mid|
    r = Integer(ranks[mid] || ranks[mid.to_s] || -1)
    next unless r == best_rank
    winner = mid if mid < winner
  end

  if best_rank < 0
    return ids.min
  end

  winner
end
