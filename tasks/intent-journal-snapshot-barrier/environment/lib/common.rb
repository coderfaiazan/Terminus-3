# frozen_string_literal: true

require "csv"
require "digest"
require "json"
require "fileutils"

module Common
  ENV_ROOT = ENV.fetch("APP_ENV_ROOT", "/app/environment")
  OUT_ROOT = ENV.fetch("APP_OUT_ROOT", "/app/output")
  STATE_DIR = File.join(OUT_ROOT, ".state")

  module_function

  def ensure_state!
    FileUtils.mkdir_p(STATE_DIR)
  end

  def read_tsv(path)
    rows = []
    CSV.foreach(path, col_sep: "\t", headers: true) do |row|
      rows << row.to_h
    end
    rows
  end

  def read_kv(path)
    kv = {}
    File.readlines(path, chomp: true).each do |line|
      next if line.strip.empty? || line.start_with?("#")
      k, v = line.split("=", 2)
      kv[k.strip] = v.strip if k && v
    end
    kv
  end

  def ranks_from_late_map
    path = File.join(ENV_ROOT, "stage_b", "tables", "late_map.tsv")
    read_tsv(path).each_with_object({}) do |row, acc|
      acc[row["mark_id"]] = Integer(row["rank"])
    end
  end

  def side_map
    path = File.join(ENV_ROOT, "stage_w", "tables", "side_map.tsv")
    read_tsv(path).each_with_object({}) do |row, acc|
      acc[row["row_id"]] = row["mark_id"]
    end
  end

  def digest_pairs(pairs)
    Digest::SHA256.hexdigest(pairs.sort.join(";"))
  end

  def write_json(path, obj)
    FileUtils.mkdir_p(File.dirname(path))
    File.write(path, JSON.pretty_generate(obj) + "\n")
  end

  def body_path
    File.join(STATE_DIR, "body_rows.json")
  end

  def write_body(ids)
    ensure_state!
    File.write(body_path, JSON.generate(ids.map(&:to_s).sort) + "\n")
  end

  def read_body
    return [] unless File.file?(body_path)
    JSON.parse(File.read(body_path))
  end
end

module OpenReg
  @ids = []

  def self.clear!
    @ids = []
  end

  def self.add(mid)
    m = mid.to_s
    @ids << m unless @ids.include?(m)
  end

  def self.all
    @ids.dup
  end
end
