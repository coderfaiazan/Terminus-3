#include "../../lib/common.h"

#include <stdio.h>

int scan_archive(const char *path) {
  FILE *f;
  if (path == 0) return -1;
  f = fopen(path, "rb");
  if (!f) return -1;
  fclose(f);
  return 0;
}
