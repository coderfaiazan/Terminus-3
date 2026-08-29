#include "packctl.hpp"
#include "../txp/rank_walk.hpp"
int phase_txp_run(LaneCfg& lane, const std::vector<std::string>* override_order, SealState& st) {
  std::vector<std::string> input = override_order ? *override_order : lane.tags;
  st.ordered_tags = rankWalkM(input, lane.prio);
  return 0;
}
