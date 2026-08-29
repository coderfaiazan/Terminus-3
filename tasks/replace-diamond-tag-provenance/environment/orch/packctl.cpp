#include "packctl.hpp"
#include "../rdx/edge_note.hpp"
#include "../txp/rank_note.hpp"
#include "../pvn/bond_note.hpp"
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
namespace fs = std::filesystem;
static std::string trim(std::string s) {
  while (!s.empty() && (s.back()=='\r'||s.back()==' '||s.back()=='\t')) s.pop_back();
  size_t i=0; while (i<s.size() && (s[i]==' '||s[i]=='\t')) ++i; return s.substr(i);
}
std::vector<LaneCfg> load_lanes(const std::string& path) {
  std::ifstream in(path); std::vector<LaneCfg> lanes; LaneCfg cur; bool open=false; std::string line;
  auto flush=[&](){ if(open && !cur.id.empty()) lanes.push_back(cur); cur=LaneCfg{}; open=false; };
  while (std::getline(in,line)) {
    line=trim(line); if (line.empty()||line[0]=='#') continue;
    if (line=="[[lane]]"){ flush(); open=true; continue; } if(!open) continue;
    if (line.rfind("id=",0)==0) cur.id=line.substr(3);
    else if (line.rfind("tags=",0)==0){ std::string rest=line.substr(5),tok; for(char ch:rest){ if(ch==','){if(!tok.empty()){cur.tags.push_back(tok);tok.clear();}} else if(ch!=' ') tok.push_back(ch);} if(!tok.empty()) cur.tags.push_back(tok);}
    else if (line.rfind("exclude=",0)==0){ std::string rest=line.substr(8),tok; for(char ch:rest){ if(ch==','){if(!tok.empty()){cur.exclude.push_back(tok);tok.clear();}} else if(ch!=' ') tok.push_back(ch);} if(!tok.empty()) cur.exclude.push_back(tok);}
    else if (line.rfind("prio.",0)==0){ auto eq=line.find('='); if(eq!=std::string::npos) cur.prio[line.substr(5,eq-5)]=std::stoi(line.substr(eq+1)); }
  }
  flush(); return lanes;
}
static void write_outputs(const SealState& st, const std::string& dir) {
  fs::create_directories(dir);
  { std::ofstream o(dir+"/lock.digest"); o<<st.lock_digest; }
  { std::ofstream o(dir+"/bundle.bin", std::ios::binary); o.write(reinterpret_cast<const char*>(st.bundle.data()), (std::streamsize)st.bundle.size()); }
  { std::ofstream o(dir+"/provenance.json"); o<<"{\n  \"leaf_id\": \""<<st.leaf_id<<"\",\n  \"artifact_sha256\": \""<<st.artifact_sha<<"\"\n}\n"; }
}
int run_seal(const std::string& lane_id, const std::vector<std::string>* tag_order_override,
             const std::string& env_root, const std::string& out_root) {
  auto lanes = load_lanes(env_root + "/data/qmap.toml");
  LaneCfg* lane=nullptr; for (auto& l: lanes) if (l.id==lane_id) lane=&l;
  if (!lane) { std::cerr<<"unknown lane\n"; return 2; }
  SealState st;
  if (phase_txp_run(*lane, tag_order_override, st)!=0) return 3;
  if (phase_rdx_run(*lane, st, st, env_root+"/graph")!=0) return 4;
  SealState out; if (phase_pvn_run(st,out)!=0) return 5;
  write_outputs(out, out_root+"/pkg/"+lane_id); return 0;
}
int main(int argc, char** argv) {
  std::string env_root="/app/environment", out_root="/app/out";
  if (argc<2){ std::cerr<<"usage: packctl seal --lane ID [--tag-order a,b]\n"; return 1; }
  std::string cmd=argv[1], lane; std::vector<std::string> tag_order; bool have_order=false;
  for (int i=2;i<argc;++i){
    std::string a=argv[i];
    if(a=="--lane"&&i+1<argc) lane=argv[++i];
    else if(a=="--tag-order"&&i+1<argc){ have_order=true; std::string rest=argv[++i],tok; for(char ch:rest){ if(ch==','){if(!tok.empty()){tag_order.push_back(tok);tok.clear();}} else tok.push_back(ch);} if(!tok.empty()) tag_order.push_back(tok);}
    else if(a=="--env-root"&&i+1<argc) env_root=argv[++i];
    else if(a=="--out-root"&&i+1<argc) out_root=argv[++i];
  }
  if(cmd=="health"){ auto lanes=load_lanes(env_root+"/data/qmap.toml"); for(auto& l:lanes) if(l.id==lane){ std::cout<<healthLine(l.id)<<"\n"<<describeEdges(l.id)<<"\n"<<formatRanks(l.prio)<<"\n"; return 0;} return 2; }
  if(cmd=="seal"){ if(lane.empty()) return 1; return run_seal(lane, have_order?&tag_order:nullptr, env_root, out_root); }
  return 1;
}
