package stage_e.coord;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

public final class phase_roll {
    private phase_roll() {}

    public static void reconcile_b(long gid, Map<String, Object> store) {
        if (store == null) {
            return;
        }
        Object prior = store.get("__gid");
        long prev = prior instanceof Number ? ((Number) prior).longValue() : 0L;
        if (gid <= prev) {
            store.put("__gid", gid);
            return;
        }
        String needle = "g" + prev;
        List<String> drop = new ArrayList<>();
        for (String key : store.keySet()) {
            if (key.startsWith("__")) {
                continue;
            }
            if (key.contains(needle)) {
                drop.add(key);
            }
        }
        for (String key : drop) {
            store.remove(key);
        }
        store.put("__gid", gid);
    }

    public static void seedTip(Map<String, Object> store, String slot, String tip, long gid) {
        store.put(slot, tip);
        store.put(slot + "@meta", Long.valueOf(gid));
    }

    public static String readTip(Map<String, Object> store, String slot) {
        Object v = store.get(slot);
        return v == null ? "" : String.valueOf(v);
    }
}
