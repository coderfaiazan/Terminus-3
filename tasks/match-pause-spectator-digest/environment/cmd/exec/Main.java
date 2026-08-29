import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

class Main {
    private static String quote(String value) {
        return "\"" + value + "\"";
    }

    public static void main(String[] args) throws IOException {
        if (args.length != 4 || !"--scenario".equals(args[0]) || !"--modes".equals(args[2])
                || !"case-q1".equals(args[1]) || !"live,pause,restore".equals(args[3])) {
            throw new IllegalArgumentException("unsupported scenario or modes");
        }
        Common.State live = run_sequence.live();
        Common.State pause = run_sequence.paused();
        Common.State restore = run_sequence.restored();
        List<Common.State> states = List.of(live, pause, restore);
        List<String> ids = List.of("live", "pause", "restore");
        List<String> rows = new ArrayList<>();
        for (int i = 0; i < states.size(); i++) {
            rows.add(ids.get(i) + ":" + states.get(i).seal + ":" + states.get(i).token);
        }
        String digest = pair_tie.commit_phase_d(rows);
        StringBuilder json = new StringBuilder("{\"scenario\":\"case-q1\",\"lanes\":[");
        for (int i = 0; i < states.size(); i++) {
            if (i > 0) json.append(',');
            Common.State state = states.get(i);
            json.append("{\"lane_id\":").append(quote(ids.get(i)))
                    .append(",\"clock_token\":").append(quote(state.token))
                    .append(",\"turn_seal\":").append(quote(state.seal))
                    .append(",\"spectator_digest\":").append(quote(digest))
                    .append(",\"epoch_id\":").append(quote(state.epoch)).append('}');
        }
        json.append("]}");
        Files.createDirectories(Path.of("/app/output"));
        Files.writeString(Path.of("/app/output/play_report.json"), json + System.lineSeparator(), StandardCharsets.UTF_8);
    }
}
