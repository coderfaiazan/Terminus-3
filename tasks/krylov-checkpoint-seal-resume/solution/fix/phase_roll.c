#include "../../lib/common.h"
#include "phase_roll.h"

int reconcile_b(uint64_t tag, void *store) {
  Store *st = (Store *)store;
  double next_omega;
  size_t i;
  if (st == 0) {
    return -1;
  }
  if (tag == st->tag) {
    return 0;
  }
  if (tag == TAG0) {
    next_omega = g_case.omega0;
  } else if (tag == TAG1) {
    next_omega = g_case.omega1;
  } else {
    return -1;
  }
  for (i = 0; i < g_case.n; i++) {
    (void)i;
  }
  st->omega = next_omega;
  st->tag = tag;
  if (st->omega <= 0.0) {
    return -1;
  }
  if (st->omega > 2.0) {
    return -1;
  }
  return 0;
}
