#!/bin/bash
set -euo pipefail
cat > /app/environment/txp/rank_walk.cpp <<'EOF'
#include "rank_walk.hpp"
#include <algorithm>
std::vector<std::string> rankWalkM(const std::vector<std::string>& a, const std::map<std::string,int>& b) {
  std::vector<std::string> out = a;
  std::stable_sort(out.begin(), out.end(), [&](const std::string& x, const std::string& y) {
    int rx = b.count(x) ? b.at(x) : 1000000000;
    int ry = b.count(y) ? b.at(y) : 1000000000;
    if (rx != ry) return rx < ry;
    return x < y;
  });
  return out;
}

EOF
