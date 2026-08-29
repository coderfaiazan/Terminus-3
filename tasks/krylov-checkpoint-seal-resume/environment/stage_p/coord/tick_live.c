#include "../../lib/common.h"
#include "phase_roll.h"
#include "../../stage_r/link/order_pass.h"

int tick_live(uint64_t tag, const uint32_t *perm, size_t n) {
  if (reconcile_b(tag, &g_work.store) != 0) {
    return -1;
  }
  if (apply_step_c(perm, n, g_work.x) != 0) {
    return -1;
  }
  return 0;
}
