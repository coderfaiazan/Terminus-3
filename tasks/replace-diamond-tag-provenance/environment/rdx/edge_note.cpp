#include "edge_note.hpp"

#include <sstream>

std::string describeEdges(const std::string& raw) {
  std::ostringstream oss;
  oss << "edges:";
  oss << raw.size();
  if (!raw.empty()) {
    oss << ":head=" << static_cast<unsigned char>(raw[0]);
  }
  return oss.str();
}
