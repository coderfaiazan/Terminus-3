#include "../../lib/common.h"
#include "pair_tie.h"

int pull_snap(const char *path, uint64_t tag) {
  return commit_phase_d(path, tag);
}
