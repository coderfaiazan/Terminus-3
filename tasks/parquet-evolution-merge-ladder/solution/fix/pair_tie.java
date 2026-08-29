package stage_k.filter;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import lib.Common;

public final class pair_tie {
    private pair_tie() {}

    public static String commit_phase_d(String part, Map<String, Object> row) {
        try {
            List<List<String>> table = Common.loadTsv(
                    Path.of(Common.ENV_ROOT, "stage_k", "tables", "promo_map.tsv"));
            String bestPath = "";
            int bestVer = -1;
            for (int i = 1; i < table.size(); i++) {
                List<String> cols = table.get(i);
                if (cols.size() < 4) {
                    continue;
                }
                if (!part.equals(cols.get(0))) {
                    continue;
                }
                int ver = Integer.parseInt(cols.get(3));
                if (ver >= bestVer) {
                    bestVer = ver;
                    bestPath = cols.get(2);
                }
            }
            if (row != null) {
                row.put("promo_path", bestPath);
            }
            return bestPath;
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    public static Map<String, String> loadPromoIndex() throws IOException {
        List<List<String>> table = Common.loadTsv(
                Path.of(Common.ENV_ROOT, "stage_k", "tables", "promo_map.tsv"));
        Map<String, String> out = new HashMap<>();
        for (int i = 1; i < table.size(); i++) {
            List<String> cols = table.get(i);
            if (cols.size() < 4) {
                continue;
            }
            out.put(cols.get(0), cols.get(2));
        }
        return out;
    }

    public static List<String> archiveKeys() throws IOException {
        List<List<String>> table = Common.loadTsv(
                Path.of(Common.ENV_ROOT, "stage_k", "tables", "promo_map.tsv"));
        List<String> keys = new ArrayList<>();
        for (int i = 1; i < table.size(); i++) {
            if (!table.get(i).isEmpty()) {
                keys.add(table.get(i).get(0));
            }
        }
        return keys;
    }
}
