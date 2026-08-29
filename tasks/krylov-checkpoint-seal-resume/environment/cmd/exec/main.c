#include "../../lib/common.h"

#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
  const char *scenario = "case-q1";
  const char *env_root = "/app/environment";
  const char *out_path = "/app/output/run_report.json";
  int i;
  for (i = 1; i < argc; i++) {
    if (strcmp(argv[i], "--scenario") == 0 && i + 1 < argc) {
      scenario = argv[++i];
    } else if (strcmp(argv[i], "--modes") == 0 && i + 1 < argc) {
      i++;
      /* modes are fixed to fresh + continued for this lab */
    }
  }
  if (run_modes(env_root, scenario, out_path) != 0) {
    fprintf(stderr, "run_modes failed\n");
    return 1;
  }
  return 0;
}
