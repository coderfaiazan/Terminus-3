package stage_n.harness;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import lib.Common;
import stage_e.coord.phase_roll;
import stage_n.link.order_pass;

public final class run_sequence {
    private run_sequence() {}

    public static final class ArmData {
        public final String side;
        public final List<PartData> parts = new ArrayList<>();

        public ArmData(String side) {
            this.side = side;
        }
    }

    public static final class PartData {
        public final String id;
        public final long gid;
        public final List<Map<String, Object>> rows = new ArrayList<>();

        public PartData(String id, long gid) {
            this.id = id;
            this.gid = gid;
        }
    }

    public static List<ArmData> loadOrderedArms(String orderId, Path fixtureDir) throws IOException {
        String[] sides;
        if ("ba".equals(orderId)) {
            sides = new String[] {"b", "a"};
        } else {
            sides = new String[] {"a", "b"};
        }
        List<ArmData> arms = new ArrayList<>();
        for (String side : sides) {
            arms.add(loadArm(side, fixtureDir.resolve("arm_" + side + ".state")));
        }
        return arms;
    }

    public static ArmData loadArm(String side, Path statePath) throws IOException {
        ArmData arm = new ArmData(side);
        List<String> lines = Files.readAllLines(statePath, StandardCharsets.UTF_8);
        PartData cur = null;
        for (String line : lines) {
            String t = line.trim();
            if (t.isEmpty() || t.startsWith("#")) {
                continue;
            }
            if (t.startsWith("PART ")) {
                String[] bits = t.split("\\s+");
                cur = new PartData(bits[1], Long.parseLong(bits[2]));
                arm.parts.add(cur);
                continue;
            }
            if (t.startsWith("ROW ") && cur != null) {
                // ROW lane tip opt_path
                String[] bits = t.split("\\s+");
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("lane", bits[1]);
                row.put("tip", bits[2]);
                String opt = bits.length > 3 ? bits[3] : "";
                if ("-".equals(opt)) {
                    opt = "";
                }
                row.put("opt_path", opt);
                row.put("part", cur.id);
                row.put("side", side);
                cur.rows.add(row);
            }
        }
        return arm;
    }

    public static List<Map<String, Object>> loadLateRows(Path latePath) throws IOException {
        List<Map<String, Object>> out = new ArrayList<>();
        List<List<String>> table = Common.loadTsv(latePath);
        for (int i = 1; i < table.size(); i++) {
            List<String> cols = table.get(i);
            if (cols.size() < 4) {
                continue;
            }
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("part", cols.get(0));
            row.put("lane", cols.get(1));
            row.put("tip", cols.get(2));
            row.put("opt_path", cols.get(3));
            row.put("late", "1");
            out.add(row);
        }
        return out;
    }

    /**
     * Rolls store and applies stage order for one part. References reconcile_b and apply_step_c only.
     */
    public static List<Map<String, Object>> prepPart(
            PartData part, Map<String, Object> store, List<Map<String, Object>> extraLate)
            throws IOException {
        phase_roll.reconcile_b(part.gid, store);
        List<Map<String, Object>> work = new ArrayList<>();
        for (Map<String, Object> row : part.rows) {
            work.add(new LinkedHashMap<>(row));
            phase_roll.seedTip(store, String.valueOf(row.get("lane")), String.valueOf(row.get("tip")), part.gid);
        }
        if (extraLate != null) {
            for (Map<String, Object> late : extraLate) {
                if (!part.id.equals(String.valueOf(late.get("part")))) {
                    continue;
                }
                Map<String, Object> row = new LinkedHashMap<>(late);
                String lane = String.valueOf(row.get("lane"));
                String stale = phase_roll.readTip(store, lane);
                Object meta = store.get(lane + "@meta");
                long tipGid = meta instanceof Number ? ((Number) meta).longValue() : -1L;
                if (tipGid >= 0L && tipGid < part.gid && stale != null && !stale.isEmpty()) {
                    // Pre-roll tip survived in the store and overrides the late arrival tip.
                    row.put("tip", stale);
                } else {
                    phase_roll.seedTip(store, lane, String.valueOf(row.get("tip")), part.gid);
                }
                String side = part.rows.isEmpty() ? "x" : String.valueOf(part.rows.get(0).get("side"));
                row.put("side", side);
                work.add(row);
            }
        }
        return order_pass.apply_step_c(work, part.gid);
    }

    public static Map<String, String> sideIndex() throws IOException {
        List<List<String>> table = Common.loadTsv(
                Path.of(Common.ENV_ROOT, "stage_a", "index", "node_pairs.tsv"));
        Map<String, String> out = new LinkedHashMap<>();
        for (int i = 1; i < table.size(); i++) {
            List<String> cols = table.get(i);
            if (cols.size() < 2) {
                continue;
            }
            out.put(cols.get(0), cols.get(1));
        }
        return out;
    }
}
