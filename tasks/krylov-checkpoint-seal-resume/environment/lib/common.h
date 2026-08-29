#ifndef COMMON_H
#define COMMON_H

#include <stddef.h>
#include <stdint.h>

#define NMAX 8
#define TAG0 1ULL
#define TAG1 2ULL

typedef struct {
  uint64_t tag;
  double omega;
} Store;

typedef struct {
  size_t n;
  int ticks;
  int mid;
  double coef[NMAX][NMAX];
  double rhs[NMAX];
  uint32_t walk_ord[NMAX];
  double walk_gain[NMAX];
  uint32_t late_ord[NMAX];
  double late_gain[NMAX];
  double omega0;
  double omega1;
} CaseCfg;

typedef struct {
  double x[NMAX];
  Store store;
  int have_snap;
} WorkState;

extern WorkState g_work;
extern CaseCfg g_case;
extern double g_perm_gain[NMAX];

int run_modes(const char *env_root, const char *scenario, const char *out_path);
int load_case(const char *env_root, const char *scenario);
void sha256_hex(const unsigned char *data, size_t len, char out_hex[65]);
void digest_vec(const double *x, size_t n, char out_hex[65]);
double gap_abs(const double *x, size_t n);
void gs_sweep(double *x, double omega, const uint32_t *ord, const double *gain, size_t n);
int write_snap(const char *path, const double *x, size_t n, uint64_t tag);
int read_snap_x(const char *path, double *x, size_t n, uint64_t *tag_out);
int tick_live(uint64_t tag, const uint32_t *perm, size_t n);
int pull_snap(const char *path, uint64_t tag);

void wipe_all(Store *store);
int probe_ord(const uint32_t *perm, size_t n);
int scan_archive(const char *path);

#endif
