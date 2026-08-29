#include "packctl.hpp"
#include "../rdx/edge_fold.hpp"
#include <fstream>
#include <sstream>
namespace {
std::string read_file(const std::string& path) {
  std::ifstream in(path, std::ios::binary); std::ostringstream ss; ss << in.rdbuf(); return ss.str();
}
std::string to_hex(const std::string& raw) {
  static const char* h = "0123456789abcdef";
  std::string o; o.resize(raw.size()*2);
  for (size_t i=0;i<raw.size();++i){ unsigned char c=(unsigned char)raw[i]; o[2*i]=h[c>>4]; o[2*i+1]=h[c&15]; }
  return o;
}
std::string unhex(const std::string& hx) {
  std::string o; o.resize(hx.size()/2);
  auto val=[](char c)->int{ if(c>='0'&&c<='9')return c-'0'; if(c>='a'&&c<='f')return c-'a'+10; return 0; };
  for (size_t i=0;i+1<hx.size();i+=2) o[i/2]=(char)((val(hx[i])<<4)|val(hx[i+1]));
  return o;
}
}
int phase_rdx_run(const LaneCfg& lane, const SealState& tags_st, SealState& st, const std::string& graph_root) {
  (void)tags_st;
  std::string tip_a = read_file(graph_root + "/tip_a/payload.bin");
  std::string tip_b = read_file(graph_root + "/tip_b/payload.bin");
  std::ostringstream graph;
  graph << "tips=tip_a,tip_b\n";
  graph << "payload_tip_a=" << to_hex(tip_a) << "\n";
  graph << "payload_tip_b=" << to_hex(tip_b) << "\n";
  std::ostringstream meta; meta << "exclude=";
  for (size_t i=0;i<lane.exclude.size();++i){ if(i) meta<<","; meta<<lane.exclude[i]; }
  meta << "\n";
  std::string mf = read_file(graph_root + "/modroot/pkg.mf");
  std::string from="tip_b", to="tip_a";
  { std::istringstream in(mf); std::string line;
    while (std::getline(in,line)) if (line.rfind("replace=",0)==0) {
      auto rest=line.substr(8); auto pos=rest.find('>');
      if (pos!=std::string::npos){ from=rest.substr(0,pos); to=rest.substr(pos+1); }
    }
  }
  std::ostringstream repl; repl << "from=" << from << "\n" << "to=" << to << "\n";
  std::string gs=graph.str(), ms=meta.str(), rs=repl.str();
  std::vector<uint8_t> a(gs.begin(), gs.end()), b(ms.begin(), ms.end()), c(rs.begin(), rs.end());
  auto rec = foldEdgeK(a,b,c);
  std::string s(rec.begin(), rec.end());
  std::string leaf="none", bodyhex;
  { std::istringstream in(s); std::string line;
    while (std::getline(in,line)) {
      if (line.rfind("leaf=",0)==0) leaf=line.substr(5);
      if (line.rfind("body=",0)==0) bodyhex=line.substr(5);
    }
  }
  st.leaf_id = leaf;
  std::string body = unhex(bodyhex);
  st.bundle.assign(body.begin(), body.end());
  return 0;
}
