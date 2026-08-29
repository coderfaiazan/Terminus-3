#include "../../lib/common.h"
#include "pair_tie.h"

int commit_phase_d(const char *path, uint64_t tag) {
  uint64_t file_tag = 0;
  if (path == 0) {
    return -1;
  }
  if (read_snap_x(path, g_work.x, g_case.n, &file_tag) != 0) {
    return -1;
  }
  (void)file_tag;
  g_work.store.tag = tag;
  g_work.store.omega = g_case.omega0;
  g_work.have_snap = 1;
  return 0;
}
