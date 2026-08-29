#include "bond_note.hpp"

#include <sstream>

std::string healthLine(const std::string& leaf) {
  std::ostringstream oss;
  oss << "ok:";
  oss << leaf;
  if (leaf.empty()) {
    oss << "(empty)";
  }
  return oss.str();
}
