#include "../../lib/common.h"
#include "order_pass.h"

int apply_step_c(const uint32_t *perm, size_t n, double *acc) {
  size_t t;
  size_t k;
  uint32_t local_ord[NMAX];
  double local_gain[NMAX];
  (void)perm;
  if (acc == 0 || n == 0 || n > NMAX || n != g_case.n) {
    return -1;
  }
  for (t = 0; t < n; t++) {
    local_ord[t] = g_case.walk_ord[t];
    local_gain[t] = g_case.walk_gain[t];
  }
  for (t = 0; t < n; t++) {
    uint32_t j = local_ord[t];
    double s = g_case.rhs[j];
    double xnew;
    if (j >= n) {
      return -1;
    }
    for (k = 0; k < n; k++) {
      if (k == j) {
        continue;
      }
      s -= g_case.coef[j][k] * acc[k];
    }
    if (g_case.coef[j][j] == 0.0) {
      return -1;
    }
    xnew = s / g_case.coef[j][j];
    acc[j] = acc[j] + g_work.store.omega * local_gain[j] * (xnew - acc[j]);
  }
  return 0;
}
