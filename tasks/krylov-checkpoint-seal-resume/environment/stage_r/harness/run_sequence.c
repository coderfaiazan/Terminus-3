#include "../../lib/common.h"

#include <stdio.h>
#include <string.h>

static void fill_gains(const double *src, size_t n) {
  size_t i;
  for (i = 0; i < n; i++) {
    g_perm_gain[i] = src[i];
  }
}

static void run_fresh(const char *snap_path, char *digest_out, double *gap_out) {
  size_t n = g_case.n;
  int s;
  memset(g_work.x, 0, sizeof(g_work.x));
  g_work.store.tag = TAG0;
  g_work.store.omega = g_case.omega0;
  g_work.have_snap = 0;
  for (s = 1; s <= g_case.ticks; s++) {
    uint64_t tag = (s < g_case.mid) ? TAG0 : TAG1;
    fill_gains(g_case.walk_gain, n);
    if (tick_live(tag, g_case.walk_ord, n) != 0) {
      *gap_out = 1.0;
      memset(digest_out, '0', 64);
      digest_out[64] = 0;
      return;
    }
    if (s == g_case.mid) {
      write_snap(snap_path, g_work.x, n, TAG1);
    }
  }
  *gap_out = gap_abs(g_work.x, n);
  digest_vec(g_work.x, n, digest_out);
}

static void run_cont(const char *snap_path, char *digest_out, double *gap_out) {
  size_t n = g_case.n;
  int s;
  memset(g_work.x, 0, sizeof(g_work.x));
  g_work.store.tag = TAG0;
  g_work.store.omega = g_case.omega0;
  g_work.have_snap = 0;
  if (pull_snap(snap_path, TAG1) != 0) {
    *gap_out = 1.0;
    memset(digest_out, '0', 64);
    digest_out[64] = 0;
    return;
  }
  for (s = g_case.mid + 1; s <= g_case.ticks; s++) {
    fill_gains(g_case.late_gain, n);
    if (tick_live(TAG1, g_case.late_ord, n) != 0) {
      *gap_out = 1.0;
      memset(digest_out, '0', 64);
      digest_out[64] = 0;
      return;
    }
  }
  *gap_out = gap_abs(g_work.x, n);
  digest_vec(g_work.x, n, digest_out);
}

int run_modes(const char *env_root, const char *scenario, const char *out_path) {
  char snap[512];
  char d_fresh[65], d_cont[65], pair[65], pair_src[140];
  double g_fresh, g_cont;
  FILE *out;
  const char *id_a = "fresh";
  char id_b[8];
  id_b[0] = 'r';
  id_b[1] = 'e';
  id_b[2] = 's';
  id_b[3] = 'u';
  id_b[4] = 'm';
  id_b[5] = 'e';
  id_b[6] = 0;
  if (load_case(env_root, scenario) != 0) {
    return -1;
  }
  snprintf(snap, sizeof snap, "/app/output/.state/mid.snap");
  run_fresh(snap, d_fresh, &g_fresh);
  run_cont(snap, d_cont, &g_cont);
  snprintf(pair_src, sizeof pair_src, "%s;%s", d_fresh, d_cont);
  sha256_hex((const unsigned char *)pair_src, strlen(pair_src), pair);
  out = fopen(out_path, "w");
  if (!out) {
    return -1;
  }
  fprintf(out,
          "{\n"
          "  \"scenario\": \"%s\",\n"
          "  \"modes\": [\n"
          "    {\n"
          "      \"mode_id\": \"%s\",\n"
          "      \"residual_abs\": %.17g,\n"
          "      \"solution_digest\": \"%s\"\n"
          "    },\n"
          "    {\n"
          "      \"mode_id\": \"%s\",\n"
          "      \"residual_abs\": %.17g,\n"
          "      \"solution_digest\": \"%s\"\n"
          "    }\n"
          "  ],\n"
          "  \"pair_digest\": \"%s\"\n"
          "}\n",
          scenario, id_a, g_fresh, d_fresh, id_b, g_cont, d_cont, pair);
  fclose(out);
  return 0;
}
