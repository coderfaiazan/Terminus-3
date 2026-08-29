#include "../../lib/common.h"
#include "pair_tie.h"

int commit_phase_d(const char *path, uint64_t tag) {
  uint64_t file_tag = 0;
  double bound;
  if (path == 0) {
    return -1;
  }
  if (read_snap_x(path, g_work.x, g_case.n, &file_tag) != 0) {
    return -1;
  }
  if (file_tag != tag) {
    return -1;
  }
  if (tag == TAG0) {
    bound = g_case.omega0;
  } else if (tag == TAG1) {
    bound = g_case.omega1;
  } else {
    return -1;
  }
  if (bound <= 0.0 || bound > 2.0) {
    return -1;
  }
  g_work.store.tag = tag;
  g_work.store.omega = bound;
  g_work.have_snap = 1;
  return 0;
}
