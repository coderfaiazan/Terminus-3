#!/usr/bin/env ruby
# frozen_string_literal: true

require "digest"

if ARGV.empty?
  warn "usage: hash_rows.rb <id:mark> [<id:mark> ...]"
  exit 2
end

payload = ARGV.map(&:to_s).sort.join(";")
puts Digest::SHA256.hexdigest(payload)
