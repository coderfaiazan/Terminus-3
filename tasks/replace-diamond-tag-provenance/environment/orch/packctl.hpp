#pragma once
#include <cstdint>
#include <map>
#include <string>
#include <vector>

struct LaneCfg {
  std::string id;
  std::vector<std::string> tags;
  std::map<std::string, int> prio;
  std::vector<std::string> exclude;
};

struct SealState {
  std::vector<std::string> ordered_tags;
  std::string leaf_id;
  std::vector<uint8_t> bundle;
  std::string artifact_sha;
  std::string lock_digest;
};

std::vector<LaneCfg> load_lanes(const std::string& path);
int phase_txp_run(LaneCfg& lane, const std::vector<std::string>* override_order, SealState& st);
int phase_rdx_run(const LaneCfg& lane, const SealState& tags_st, SealState& st, const std::string& graph_root);
int phase_pvn_run(const SealState& in, SealState& out);
int run_seal(const std::string& lane_id, const std::vector<std::string>* tag_order_override,
             const std::string& env_root, const std::string& out_root);
