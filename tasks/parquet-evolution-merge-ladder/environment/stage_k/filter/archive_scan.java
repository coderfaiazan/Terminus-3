package stage_k.filter;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import lib.Common;

public final class archive_scan {
    private archive_scan() {}

    public static List<String> list_parts() throws IOException {
        List<List<String>> table = Common.loadTsv(
                Path.of(Common.ENV_ROOT, "stage_k", "tables", "promo_map.tsv"));
        List<String> out = new ArrayList<>();
        for (int i = 1; i < table.size(); i++) {
            List<String> cols = table.get(i);
            if (!cols.isEmpty()) {
                out.add(cols.get(0));
            }
        }
        return out;
    }
}
