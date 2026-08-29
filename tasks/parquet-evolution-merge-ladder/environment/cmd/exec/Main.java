package cmd.exec;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import lib.Common;
import stage_k.filter.pair_tie;
import stage_n.harness.run_sequence;

public final class Main {
    public static void main(String[] args) throws Exception {
        String scenario = "";
        String ordersRaw = "ab,ba";
        for (int i = 0; i < args.length; i++) {
            if ("--scenario".equals(args[i]) && i + 1 < args.length) {
                scenario = args[++i];
            } else if ("--orders".equals(args[i]) && i + 1 < args.length) {
                ordersRaw = args[++i];
            }
        }
        if (scenario.isEmpty()) {
            System.err.println("usage: exec --scenario <id> --orders ab,ba");
            System.exit(2);
        }

        Common.ensureDirs();
        String scenarioKey = scenario.replace('-', '_');
        Path scenarioEnv = Path.of(Common.ENV_ROOT, "stage_n", "scenarios", scenarioKey + ".env");
        Map<String, String> kv = Common.readKv(scenarioEnv);
        Path fixtureDir = Path.of(Common.ENV_ROOT, kv.getOrDefault("FIXTURE_DIR", "fixtures/case_q1"));
        List<Map<String, Object>> lateRows = run_sequence.loadLateRows(fixtureDir.resolve("late_rows.tsv"));
        Map<String, String> pairIndex = run_sequence.sideIndex();

        String[] orders = ordersRaw.split(",");
        StringBuilder json = new StringBuilder();
        json.append("{\"scenario\":\"").append(Common.escape(scenario)).append("\",\"orders\":[");

        for (int oi = 0; oi < orders.length; oi++) {
            String orderId = orders[oi].trim();
            if (oi > 0) {
                json.append(',');
            }
            Map<String, Object> store = new LinkedHashMap<>();
            List<run_sequence.ArmData> arms = run_sequence.loadOrderedArms(orderId, fixtureDir);
            Map<String, Agg> aggs = new TreeMap<>();

            for (run_sequence.ArmData arm : arms) {
                for (run_sequence.PartData part : arm.parts) {
                    List<Map<String, Object>> prepared = run_sequence.prepPart(part, store, lateRows);
                    for (Map<String, Object> row : prepared) {
                        String partId = String.valueOf(row.get("part"));
                        String pathTok = pair_tie.commit_phase_d(partId, row);
                        String laneId = String.valueOf(row.get("lane"));
                        if (pathTok.contains("@")) {
                            laneId = laneId + "x" + pathTok.substring(pathTok.indexOf('@') + 1);
                        }
                        String tip = String.valueOf(row.get("tip"));
                        String path = pathTok.contains("@")
                                ? pathTok.substring(0, pathTok.indexOf('@'))
                                : pathTok;
                        Object keep = row.get("path_keep");
                        Object opt = row.get("opt_path");
                        if (keep != null && String.valueOf(keep).length() > 0
                                && !"-".equals(String.valueOf(keep))) {
                            path = path + "." + keep;
                        } else if (opt != null && String.valueOf(opt).length() > 0
                                && !"-".equals(String.valueOf(opt))) {
                            path = path + "." + opt;
                        }
                        Object orderStamp = row.get("order_stamp");
                        if (orderStamp != null && String.valueOf(orderStamp).length() > 0) {
                            path = path + "#" + orderStamp;
                        }
                        String cleanLane = laneId.replaceAll("x[0-9]+$", "");
                        String mark = pairIndex.getOrDefault(cleanLane, String.valueOf(row.get("side")));
                        Map<String, String> shape = new TreeMap<>();
                        shape.put("lane_id", cleanLane);
                        shape.put("tip", tip);
                        shape.put("path", path);
                        shape.put("mark", mark);
                        String dig = Common.shapeDigest(shape);
                        String reportLane = laneId;
                        Agg agg = aggs.get(reportLane);
                        if (agg == null) {
                            agg = new Agg();
                            aggs.put(reportLane, agg);
                        }
                        agg.count++;
                        agg.shapeDigest = dig;
                        agg.shape = shape;
                    }
                }
            }

            Map<String, String> laneDigests = new TreeMap<>();
            json.append("{\"order_id\":\"").append(Common.escape(orderId)).append("\",\"lanes\":[");
            int li = 0;
            for (Map.Entry<String, Agg> e : aggs.entrySet()) {
                if (li > 0) {
                    json.append(',');
                }
                li++;
                laneDigests.put(e.getKey(), e.getValue().shapeDigest);
                json.append("{\"lane_id\":\"").append(Common.escape(e.getKey())).append("\",");
                json.append("\"row_count\":").append(e.getValue().count).append(',');
                json.append("\"shape_digest\":\"").append(e.getValue().shapeDigest).append("\"}");
            }
            String ladder = Common.ladderDigest(laneDigests);
            json.append("],\"ladder_digest\":\"").append(ladder).append("\"}");
        }

        json.append("]}");
        Path out = Common.OUT_DIR.resolve("lane_report.json");
        Files.writeString(out, json.toString(), StandardCharsets.UTF_8);
    }

    private static final class Agg {
        int count;
        String shapeDigest = "";
        Map<String, String> shape;
    }
}
