package stage_e.coord;

import java.util.Map;

public final class legacy_roll {
    private legacy_roll() {}

    public static void wipe_all(Map<String, Object> store) {
        if (store == null) {
            return;
        }
        store.clear();
    }
}
