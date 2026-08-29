package tools;

import lib.Common;

import java.util.Map;
import java.util.TreeMap;

/** Local digest helper mirroring the disclosed shape and ladder formulas. */
public final class hash_rows {
    public static void main(String[] args) {
        if (args.length >= 1 && "shape".equals(args[0])) {
            Map<String, String> shape = new TreeMap<>();
            for (int i = 1; i + 1 < args.length; i += 2) {
                shape.put(args[i], args[i + 1]);
            }
            System.out.println(Common.shapeDigest(shape));
            return;
        }
        if (args.length >= 1 && "ladder".equals(args[0])) {
            Map<String, String> pairs = new TreeMap<>();
            for (int i = 1; i + 1 < args.length; i += 2) {
                pairs.put(args[i], args[i + 1]);
            }
            System.out.println(Common.ladderDigest(pairs));
            return;
        }
        System.err.println("usage: hash_rows shape <k v>... | hash_rows ladder <lane dig>...");
        System.exit(2);
    }
}
