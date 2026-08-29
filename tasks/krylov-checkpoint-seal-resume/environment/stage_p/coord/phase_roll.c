#include "../../lib/common.h"
#include "phase_roll.h"

int reconcile_b(uint64_t tag, void *store) {
  Store *st = (Store *)store;
  if (st == 0) {
    return -1;
  }
  if (tag == st->tag) {
    return 0;
  }
  st->tag = tag;
  return 0;
}
