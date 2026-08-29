#include "rank_note.hpp"

#include <sstream>

std::string formatRanks(const std::map<std::string, int>& m) {
  std::ostringstream oss;
  oss << "ranks=";
  for (const auto& kv : m) {
    oss << kv.first << ":" << kv.second << ";";
  }
  return oss.str();
}
