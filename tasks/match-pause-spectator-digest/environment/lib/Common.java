import java.util.LinkedHashMap;
import java.util.Map;

class Common {
    static final class State {
        String epoch;
        String token;
        String seal;
        boolean held;
        final Map<String, String> saved = new LinkedHashMap<>();

        State(String epoch, String token, String seal) {
            this.epoch = epoch;
            this.token = token;
            this.seal = seal;
        }

        State copy() {
            State out = new State(epoch, token, seal);
            out.held = held;
            out.saved.putAll(saved);
            return out;
        }
    }

    static State fresh() {
        return new State("epoch-7", "clock-7", "seal-7");
    }

    static void save(State state) {
        state.saved.put("epoch", state.epoch);
        state.saved.put("token", state.token);
        state.saved.put("seal", state.seal);
    }
}
