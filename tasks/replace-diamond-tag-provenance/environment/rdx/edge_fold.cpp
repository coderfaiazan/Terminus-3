#include "edge_fold.hpp"
#include <algorithm>
#include <sstream>
#include <string>
namespace {
std::string get_kv(const std::string& blob, const std::string& key) {
  std::istringstream in(blob); std::string line; std::string prefix = key + "=";
  while (std::getline(in, line)) if (line.rfind(prefix, 0) == 0) return line.substr(prefix.size());
  return {};
}
std::vector<std::string> split_csv(const std::string& s) {
  std::vector<std::string> out; std::string cur;
  for (char ch : s) {
    if (ch == ',') { if (!cur.empty()) out.push_back(cur); cur.clear(); }
    else if (ch != ' ' && ch != '\r') cur.push_back(ch);
  }
  if (!cur.empty()) out.push_back(cur);
  return out;
}
}
std::vector<uint8_t> foldEdgeK(const std::vector<uint8_t>& a, const std::vector<uint8_t>& b, const std::vector<uint8_t>& c) {
  std::string graph(a.begin(), a.end());
  std::string meta(b.begin(), b.end());
  std::string repl(c.begin(), c.end());
  auto tips = split_csv(get_kv(graph, "tips"));
  auto excludes = split_csv(get_kv(meta, "exclude"));
  std::string replace_from = get_kv(repl, "from");
  std::string replace_to = get_kv(repl, "to");
  std::vector<std::string> cur = tips;
  if (!replace_from.empty()) for (auto& t : cur) if (t == replace_from) t = replace_to;
  std::vector<std::string> kept;
  for (const auto& t : cur) if (std::find(excludes.begin(), excludes.end(), t) == excludes.end()) kept.push_back(t);
  if (kept.empty() && !cur.empty()) kept.push_back(cur.front());
  std::string chosen = kept.empty() ? std::string("none") : kept.front();
  std::string payloads = get_kv(graph, "payload_" + chosen);
  std::string rec = "leaf=" + chosen + "\nbody=" + payloads + "\n";
  return std::vector<uint8_t>(rec.begin(), rec.end());
}
