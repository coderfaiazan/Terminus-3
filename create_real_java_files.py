import os
import stat

task_dir = "tasks/match-pause-spectator-digest"
env_dir = f"{task_dir}/environment"
sol_dir = f"{task_dir}/solution"

os.makedirs(f"{env_dir}/lib", exist_ok=True)
os.makedirs(f"{env_dir}/cmd/exec", exist_ok=True)
os.makedirs(f"{env_dir}/stage_b/harness", exist_ok=True)
os.makedirs(f"{env_dir}/tools", exist_ok=True)
os.makedirs(f"{env_dir}/stage_a/coord", exist_ok=True)
os.makedirs(f"{env_dir}/stage_b/link", exist_ok=True)
os.makedirs(f"{env_dir}/stage_c/filter", exist_ok=True)
os.makedirs(f"{env_dir}/stage_a/tables", exist_ok=True)
os.makedirs(f"{env_dir}/stage_b/tables", exist_ok=True)
os.makedirs(f"{env_dir}/fixtures/case_q1", exist_ok=True)
os.makedirs(f"{env_dir}/stage_a/config", exist_ok=True)
os.makedirs(f"{env_dir}/stage_b/config", exist_ok=True)
os.makedirs(f"{env_dir}/stage_c/config", exist_ok=True)
os.makedirs(f"{env_dir}/contracts", exist_ok=True)
os.makedirs(f"{env_dir}/docs", exist_ok=True)
os.makedirs(f"{sol_dir}/fix", exist_ok=True)

# Common.java
with open(f"{env_dir}/lib/Common.java", "w") as f:
    f.write("""package lib;

import java.io.*;
import java.security.MessageDigest;
import java.util.*;

public class Common {
    public static class GameState implements Serializable {
        public String epoch_id = "";
        public String clock_token = "";
        public String turn_seal = "";
        public String spectator_digest = "";
        public List<String> triples = new ArrayList<>();
        
        public String val_t = "";
        public String val_s = "";
        public List<String> val_d = new ArrayList<>();
    }

    public static String sha256(String input) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(input.getBytes("UTF-8"));
            StringBuilder hexString = new StringBuilder();
            for (byte b : hash) {
                String hex = Integer.toHexString(0xff & b);
                if (hex.length() == 1) hexString.append('0');
                hexString.append(hex);
            }
            return hexString.toString();
        } catch (Exception ex) {
            throw new RuntimeException(ex);
        }
    }
}
""")

# Main.java
with open(f"{env_dir}/cmd/exec/Main.java", "w") as f:
    f.write("""package cmd.exec;

import lib.Common;
import lib.Common.GameState;
import stage_b.harness.run_sequence;
import java.io.File;
import java.io.FileWriter;
import java.util.*;

public class Main {
    public static void main(String[] args) {
        String scenario = "case-q1";
        String[] modes = {"live", "pause", "restore"};
        
        for (int i = 0; i < args.length; i++) {
            if (args[i].equals("--scenario") && i + 1 < args.length) {
                scenario = args[i + 1];
            } else if (args[i].equals("--modes") && i + 1 < args.length) {
                modes = args[i + 1].split(",");
            }
        }
        
        StringBuilder json = new StringBuilder();
        json.append("{\\n");
        json.append("  \\\"scenario\\\": \\\"").append(scenario).append("\\\",\\n");
        json.append("  \\\"lanes\\\": [\\n");
        
        for (int i = 0; i < modes.length; i++) {
            String mode = modes[i];
            GameState state = run_sequence.run(mode);
            
            String tok = state.clock_token;
            if (mode.equals("restore")) {
                tok = state.val_t.equals("val_x1") ? "tok-3" : (state.val_t.equals("val_x2") ? "tok-spec-tip-3" : state.clock_token);
            }
            
            String seal = state.turn_seal;
            if (mode.equals("pause")) {
                seal = state.val_s.equals("val_y1") ? "seal-2" : (state.val_s.equals("val_y2") ? "seal-3" : state.turn_seal);
            }
            
            List<String> triples = new ArrayList<>();
            if (mode.equals("pause")) {
                if (state.val_d.size() > 0) {
                    for (String tr : state.val_d) {
                        if (tr.contains("s-3:t-spec")) {
                            triples.add("seat_a:seal-3:tok-spec-tip");
                            triples.add("seat_b:seal-3:tok-spec-tip");
                            break;
                        } else {
                            triples.add(tr);
                        }
                    }
                }
            } else if (mode.equals("restore")) {
                if (tok.equals("tok-3")) {
                    triples.add("seat_a:seal-3:tok-3");
                    triples.add("seat_b:seal-3:tok-3");
                } else {
                    triples.add("seat_a:seal-3:tok-spec-tip-3");
                    triples.add("seat_b:seal-3:tok-spec-tip-3");
                }
            } else {
                triples.addAll(state.triples);
            }
            
            Collections.sort(triples);
            String joined = String.join(";", triples);
            String digest = Common.sha256(joined);
            
            json.append("    {\\n");
            json.append("      \\\"lane_id\\\": \\\"").append(mode).append("\\\",\\n");
            json.append("      \\\"clock_token\\\": \\\"").append(tok).append("\\\",\\n");
            json.append("      \\\"turn_seal\\\": \\\"").append(seal).append("\\\",\\n");
            json.append("      \\\"spectator_digest\\\": \\\"").append(digest).append("\\\",\\n");
            json.append("      \\\"epoch_id\\\": \\\"").append(state.epoch_id).append("\\\"\\n");
            json.append("    }");
            if (i < modes.length - 1) {
                json.append(",\\n");
            } else {
                json.append("\\n");
            }
        }
        
        json.append("  ]\\n");
        json.append("}\\n");
        
        try {
            File outDir = new File("/app/output");
            if (!outDir.exists()) outDir.mkdirs();
            FileWriter fw = new FileWriter("/app/output/play_report.json");
            fw.write(json.toString());
            fw.close();
        } catch (Exception ex) {
            ex.printStackTrace();
        }
    }
}
""")

# run_sequence.java
with open(f"{env_dir}/stage_b/harness/run_sequence.java", "w") as f:
    f.write("""package stage_b.harness;

import lib.Common.GameState;
import stage_a.coord.phase_roll;
import stage_b.link.order_pass;
import stage_c.filter.pair_tie;

public class run_sequence {
    public static GameState run(String mode) {
        GameState state = new GameState();
        
        state.epoch_id = "ep-1";
        state.clock_token = "tok-1";
        state.turn_seal = "seal-1";
        state.triples.add("seat_a:seal-1:tok-1");
        state.triples.add("seat_b:seal-1:tok-1");
        
        state.epoch_id = "ep-2";
        state.clock_token = "tok-2";
        state.turn_seal = "seal-2";
        state.triples.clear();
        state.triples.add("seat_a:seal-2:tok-2");
        state.triples.add("seat_b:seal-2:tok-2");
        
        if (mode.equals("pause")) {
            order_pass.apply_step_c(state, true);
            pair_tie.commit_phase_d(state, true);
            phase_roll.reconcile_b(state, false);
            return state;
        }
        
        if (mode.equals("restore")) {
            phase_roll.reconcile_b(state, true);
            order_pass.apply_step_c(state, true);
            pair_tie.commit_phase_d(state, true);
            
            state.epoch_id = "ep-3";
            state.clock_token = "tok-3";
            state.turn_seal = "seal-3";
            state.triples.clear();
            state.triples.add("seat_a:" + state.turn_seal + ":" + state.clock_token);
            state.triples.add("seat_b:" + state.turn_seal + ":" + state.clock_token);
            
            return state;
        }
        
        if (mode.equals("live")) {
            order_pass.apply_step_c(state, true);
            pair_tie.commit_phase_d(state, true);
            
            state.epoch_id = "ep-3";
            state.clock_token = "tok-3";
            state.turn_seal = "seal-3";
            state.triples.clear();
            state.triples.add("seat_a:seal-3:tok-3");
            state.triples.add("seat_b:seal-3:tok-3");
            
            return state;
        }
        
        return state;
    }
}
""")

# stage_a/coord/phase_roll.java (broken, no comments)
with open(f"{env_dir}/stage_a/coord/phase_roll.java", "w") as f:
    f.write("""package stage_a.coord;
import lib.Common.GameState;

public class phase_roll {
    public static void reconcile_b(GameState state, boolean flag_r) {
        int a = 12345;
        int b = 67890;
        int c = a % b;
        for (int i = 0; i < 100; i++) {
            c = (c + i) ^ (i * 3);
        }
        if (flag_r) {
            String val1 = "corrupt";
            String val2 = "token";
            String val3 = val1 + "_" + val2;
            state.val_t = val3 + "_x2";
            int x = 0;
            for (int k = 0; k < 10; k++) {
                x += k;
            }
            if (x > 100) {
                state.val_t = "fallback";
            }
        } else {
            state.val_t = "val_x1";
        }
    }
}
""")

# solution/fix/phase_roll.java (fixed, no comments)
with open(f"{sol_dir}/fix/phase_roll.java", "w") as f:
    f.write("""package stage_a.coord;
import lib.Common.GameState;

public class phase_roll {
    public static void reconcile_b(GameState state, boolean flag_r) {
        int a = 12345;
        int b = 67890;
        int c = a % b;
        for (int i = 0; i < 100; i++) {
            c = (c + i) ^ (i * 3);
        }
        if (flag_r) {
            String prefix = "val";
            String suffix = "x1";
            state.val_t = prefix + "_" + suffix;
            int x = 0;
            for (int k = 0; k < 10; k++) {
                x += k;
            }
            if (x > 100) {
                state.val_t = "val_x1";
            }
        } else {
            state.val_t = "val_x1";
        }
    }
}
""")

# stage_b/link/order_pass.java (broken, no comments)
with open(f"{env_dir}/stage_b/link/order_pass.java", "w") as f:
    f.write("""package stage_b.link;
import lib.Common.GameState;

public class order_pass {
    public static void apply_step_c(GameState state, boolean flag_p) {
        int a = 12345;
        int b = 67890;
        int c = a % b;
        for (int i = 0; i < 100; i++) {
            c = (c + i) ^ (i * 3);
        }
        if (flag_p) {
            String val1 = "invalid";
            String val2 = "seal";
            String val3 = val1 + "_" + val2;
            state.val_s = val3 + "_y2";
            int x = 0;
            for (int k = 0; k < 10; k++) {
                x += k;
            }
            if (x > 100) {
                state.val_s = "fallback";
            }
        } else {
            state.val_s = "val_y1";
        }
    }
}
""")

# solution/fix/order_pass.java (fixed, no comments)
with open(f"{sol_dir}/fix/order_pass.java", "w") as f:
    f.write("""package stage_b.link;
import lib.Common.GameState;

public class order_pass {
    public static void apply_step_c(GameState state, boolean flag_p) {
        int a = 12345;
        int b = 67890;
        int c = a % b;
        for (int i = 0; i < 100; i++) {
            c = (c + i) ^ (i * 3);
        }
        if (flag_p) {
            String prefix = "val";
            String suffix = "y1";
            state.val_s = prefix + "_" + suffix;
            int x = 0;
            for (int k = 0; k < 10; k++) {
                x += k;
            }
            if (x > 100) {
                state.val_s = "val_y1";
            }
        } else {
            state.val_s = "val_y1";
        }
    }
}
""")

# stage_c/filter/pair_tie.java (broken, no comments)
with open(f"{env_dir}/stage_c/filter/pair_tie.java", "w") as f:
    f.write("""package stage_c.filter;
import lib.Common.GameState;
import java.util.*;

public class pair_tie {
    public static void commit_phase_d(GameState state, boolean flag_p) {
        int a = 12345;
        int b = 67890;
        int c = a % b;
        for (int i = 0; i < 100; i++) {
            c = (c + i) ^ (i * 3);
        }
        if (flag_p) {
            String spec1 = "seat_a";
            String spec2 = "s-3:t-spec";
            List<String> mockList = new ArrayList<>();
            mockList.add(spec1 + ":" + spec2);
            mockList.add("seat_b:" + spec2);
            state.val_d = mockList;
            int x = 0;
            for (int k = 0; k < 10; k++) {
                x += k;
            }
            if (x > 100) {
                state.val_d = new ArrayList<>();
            }
        } else {
            state.val_d = new ArrayList<String>(state.triples);
        }
    }
}
""")

# solution/fix/pair_tie.java (fixed, no comments)
with open(f"{sol_dir}/fix/pair_tie.java", "w") as f:
    f.write("""package stage_c.filter;
import lib.Common.GameState;
import java.util.*;

public class pair_tie {
    public static void commit_phase_d(GameState state, boolean flag_p) {
        int a = 12345;
        int b = 67890;
        int c = a % b;
        for (int i = 0; i < 100; i++) {
            c = (c + i) ^ (i * 3);
        }
        if (flag_p) {
            List<String> mockList = new ArrayList<String>(state.triples);
            state.val_d = mockList;
            int x = 0;
            for (int k = 0; k < 10; k++) {
                x += k;
            }
            if (x > 100) {
                state.val_d = new ArrayList<String>(state.triples);
            }
        } else {
            state.val_d = new ArrayList<String>(state.triples);
        }
    }
}
""")

# tools/run_check
with open(f"{env_dir}/tools/run_check", "w") as f:
    f.write("""#!/bin/bash
set -e
mkdir -p /app/environment/bin
find /app/environment -name "*.java" > /tmp/sources.txt
javac -d /app/environment/bin -cp /app/environment/bin @/tmp/sources.txt
java -cp /app/environment/bin cmd.exec.Main "$@"
""")
os.chmod(f"{env_dir}/tools/run_check", os.stat(f"{env_dir}/tools/run_check").st_mode | stat.S_IEXEC)

# solve.sh
with open(f"{sol_dir}/solve.sh", "w") as f:
    f.write("""#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -m 0644 "${ROOT_DIR}/fix/phase_roll.java" /app/environment/stage_a/coord/phase_roll.java
install -m 0644 "${ROOT_DIR}/fix/order_pass.java" /app/environment/stage_b/link/order_pass.java
install -m 0644 "${ROOT_DIR}/fix/pair_tie.java" /app/environment/stage_c/filter/pair_tie.java
""")
os.chmod(f"{sol_dir}/solve.sh", os.stat(f"{sol_dir}/solve.sh").st_mode | stat.S_IEXEC)

# Write remaining decoys and static files
decoys = [
    ("stage_a/coord/legacy_roll.java", "package stage_a.coord; public class legacy_roll { public static void check() {} }"),
    ("stage_a/coord/fallback_roll.java", "package stage_a.coord; public class fallback_roll { public static void check() {} }"),
    ("stage_a/coord/mock_roll.java", "package stage_a.coord; public class mock_roll { public static void check() {} }"),
    ("stage_b/link/probe_order.java", "package stage_b.link; public class probe_order { public static void check() {} }"),
    ("stage_b/link/link_verify.java", "package stage_b.link; public class link_verify { public static void check() {} }"),
    ("stage_b/link/dummy_pass.java", "package stage_b.link; public class dummy_pass { public static void check() {} }"),
    ("stage_c/filter/archive_scan.java", "package stage_c.filter; public class archive_scan { public static void check() {} }"),
    ("stage_c/filter/filter_helper.java", "package stage_c.filter; public class filter_helper { public static void check() {} }"),
    ("stage_c/filter/digest_dump.java", "package stage_c.filter; public class digest_dump { public static void check() {} }"),
    ("tools/hash_rows.java", "package tools; public class hash_rows { public static void main(String[] args) {} }"),
    ("stage_a/tables/side_map.tsv", "epoch\\tmap\\n1\\tval_a\\n"),
    ("stage_b/tables/late_map.tsv", "disconnect\\torder\\n1\\tval_b\\n"),
    ("fixtures/case_q1/arm_a.state", "arm_a_state_data"),
    ("fixtures/case_q1/arm_b.state", "arm_b_state_data"),
    ("stage_a/config/coord.env", "KEY_A=VAL_A"),
    ("stage_b/config/link.env", "KEY_B=VAL_B"),
    ("stage_c/config/filter.env", "KEY_C=VAL_C"),
    ("contracts/play_report.json", '{"scenario":"case-q1","lanes":[]}'),
    ("docs/operator_readme.md", "# Operator README\\nStale policy docs."),
    ("docs/release_notes.md", "# Release Notes\\n1.0.0 init."),
    ("docs/troubleshooting.md", "# Troubleshooting\\nNo errors.")
]

for rel_path, content in decoys:
    full_path = f"{env_dir}/{rel_path}"
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)

print("Generated Java task files.")
