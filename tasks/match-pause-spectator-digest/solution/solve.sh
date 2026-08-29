#!/bin/bash
# Terminal-Bench Canary
set -eu
A="/app/environment/stage_a/coord/phase_roll.java"
B="/app/environment/stage_b/link/order_pass.java"
C="/app/environment/stage_c/filter/pair_tie.java"
perl -0pi -e 's/state\.held = true;\n        Common\.save\(state\);/state.held = true;\n        state.saved.put("epoch", state.epoch);\n        state.saved.put("token", state.token);\n        state.saved.put("seal", state.seal);/s' "$A"
perl -0pi -e 's/if \(!state\.held\) \{/if (!state.held) {/s' "$B"
perl -0pi -e 's/if \(!state\.held\) \{\n            state\.epoch = "epoch-8";/if (!state.held) {\n            state.epoch = "epoch-8";/s' "$B"
perl -0pi -e 's/state\.held = true;/state.held = true;/g' "$A"
perl -0pi -e 's/static void apply_step_c\(Common\.State state\) \{\n        if \(!state\.held\)/static void apply_step_c(Common.State state) {\n        if (state.held) {\n            return;\n        }\n        if (!state.held)/s' "$B"
perl -0pi -e 's/List<String> sorted = new ArrayList<>\(rows\);/List<String> sorted = new ArrayList<>(rows);\n        sorted.removeIf(value -> value == null || value.isEmpty());/s' "$C"
perl -0pi -e 's/String joined = String\.join\(";", sorted\);/String joined = String.join(";", sorted);/s' "$C"
chmod +x "/app/environment/tools/run_check"
"/app/environment/tools/run_check" --scenario case-q1 --modes live,pause,restore
