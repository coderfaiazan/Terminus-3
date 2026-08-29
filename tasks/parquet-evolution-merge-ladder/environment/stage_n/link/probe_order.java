package stage_n.link;

import java.util.List;
import java.util.Map;

public final class probe_order {
    private probe_order() {}

    public static int count_marked(List<Map<String, Object>> rows) {
        int n = 0;
        if (rows == null) {
            return 0;
        }
        for (Map<String, Object> row : rows) {
            if (row != null && row.containsKey("bound")) {
                n++;
            }
        }
        return n;
    }
}
