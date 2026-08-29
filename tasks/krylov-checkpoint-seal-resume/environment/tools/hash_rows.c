#include "../lib/common.h"

#include <stdio.h>

int main(void) {
  double x[NMAX];
  char hex[65];
  size_t n = 0;
  while (n < NMAX && scanf("%lf", &x[n]) == 1) n++;
  if (n == 0) return 1;
  digest_vec(x, n, hex);
  printf("%s\n", hex);
  return 0;
}
