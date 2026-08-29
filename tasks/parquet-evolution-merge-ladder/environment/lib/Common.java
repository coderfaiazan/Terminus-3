package lib;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public final class Common {
    public static final String ENV_ROOT = "/app/environment";
    public static final Path OUT_DIR = Path.of("/app/output");
    public static final Path STATE_DIR = OUT_DIR.resolve(".state");

    private Common() {}

    public static Map<String, String> readKv(Path path) throws IOException {
        Map<String, String> out = new LinkedHashMap<>();
        for (String line : Files.readAllLines(path, StandardCharsets.UTF_8)) {
            String t = line.trim();
            if (t.isEmpty() || t.startsWith("#")) {
                continue;
            }
            int eq = t.indexOf('=');
            if (eq > 0) {
                out.put(t.substring(0, eq).trim(), t.substring(eq + 1).trim());
            }
        }
        return out;
    }

    public static List<List<String>> loadTsv(Path path) throws IOException {
        List<List<String>> rows = new ArrayList<>();
        for (String line : Files.readAllLines(path, StandardCharsets.UTF_8)) {
            String t = line.trim();
            if (t.isEmpty()) {
                continue;
            }
            String[] parts = t.split("\t", -1);
            List<String> cols = new ArrayList<>();
            Collections.addAll(cols, parts);
            rows.add(cols);
        }
        return rows;
    }

    public static String sha256Hex(String payload) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] dig = md.digest(payload.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(dig.length * 2);
            for (byte b : dig) {
                sb.append(String.format("%02x", b));
            }
            return sb.toString();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    public static String canonicalJson(Map<String, String> obj) {
        TreeMap<String, String> sorted = new TreeMap<>(obj);
        StringBuilder sb = new StringBuilder();
        sb.append('{');
        boolean first = true;
        for (Map.Entry<String, String> e : sorted.entrySet()) {
            if (!first) {
                sb.append(',');
            }
            first = false;
            sb.append('"').append(escape(e.getKey())).append('"').append(':');
            sb.append('"').append(escape(e.getValue())).append('"');
        }
        sb.append('}');
        return sb.toString();
    }

    public static String escape(String s) {
        return s.replace("\\", "\\\\").replace("\"", "\\\"");
    }

    public static void ensureDirs() throws IOException {
        Files.createDirectories(OUT_DIR);
        Files.createDirectories(STATE_DIR);
    }

    public static String shapeDigest(Map<String, String> shape) {
        return sha256Hex(canonicalJson(shape));
    }

    public static String ladderDigest(Map<String, String> laneToShapeDigest) {
        List<String> pairs = new ArrayList<>();
        for (Map.Entry<String, String> e : new TreeMap<>(laneToShapeDigest).entrySet()) {
            pairs.add(e.getKey() + ":" + e.getValue());
        }
        return sha256Hex(String.join(";", pairs));
    }
}
