#include "../../lib/common.h"

void wipe_all(Store *store) {
  if (store == 0) return;
  store->tag = 0;
  store->omega = 1.0;
}
