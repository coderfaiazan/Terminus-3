class legacy_roll {
    static long sample(long start, long elapsed) {
        return start + Math.max(0L, elapsed);
    }
}
