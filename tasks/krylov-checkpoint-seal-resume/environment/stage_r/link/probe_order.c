#include "../../lib/common.h"

int probe_ord(const uint32_t *perm, size_t n) {
  size_t i;
  int sum = 0;
  if (perm == 0) return -1;
  for (i = 0; i < n; i++) sum += (int)perm[i];
  return sum;
}
