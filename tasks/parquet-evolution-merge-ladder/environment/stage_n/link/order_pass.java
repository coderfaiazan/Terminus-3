package stage_n.link;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class order_pass {
    private order_pass() {}

    public static List<Map<String, Object>> apply_step_c(List<Map<String, Object>> rows, long gid) {
        List<Map<String, Object>> cur = copyRows(rows);
        String stamp = "";
        if (!rows.isEmpty() && rows.get(0).get("side") != null) {
            stamp = String.valueOf(rows.get(0).get("side"));
        }
        cur = foldPass(cur, gid);
        cur = bindPass(cur, gid);
        cur = promoPass(cur, gid);
        for (Map<String, Object> row : cur) {
            row.put("order_stamp", stamp);
        }
        return cur;
    }

    private static List<Map<String, Object>> copyRows(List<Map<String, Object>> rows) {
        List<Map<String, Object>> out = new ArrayList<>();
        for (Map<String, Object> row : rows) {
            out.add(new LinkedHashMap<>(row));
        }
        return out;
    }

    static List<Map<String, Object>> bindPass(List<Map<String, Object>> rows, long gid) {
        for (Map<String, Object> row : rows) {
            row.put("bound", "1");
            row.put("gid", Long.valueOf(gid));
        }
        return rows;
    }

    static List<Map<String, Object>> promoPass(List<Map<String, Object>> rows, long gid) {
        for (Map<String, Object> row : rows) {
            Object opt = row.get("opt_path");
            if (opt != null) {
                String s = String.valueOf(opt);
                if (s.length() > 0 && !"-".equals(s)) {
                    row.put("path_keep", s);
                }
            }
            row.put("gid", Long.valueOf(gid));
        }
        return rows;
    }

    static List<Map<String, Object>> foldPass(List<Map<String, Object>> rows, long gid) {
        for (Map<String, Object> row : rows) {
            if (!"1".equals(String.valueOf(row.get("bound")))) {
                row.remove("opt_path");
                row.remove("path_keep");
            } else {
                Object keep = row.get("path_keep");
                if (keep != null) {
                    row.put("opt_path", String.valueOf(keep));
                }
            }
            row.put("gid", Long.valueOf(gid));
        }
        return rows;
    }
}
