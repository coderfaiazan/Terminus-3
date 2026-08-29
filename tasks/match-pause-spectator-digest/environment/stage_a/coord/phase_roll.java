class phase_roll {
    static void reconcile_b(Common.State state) {
        state.held = true;
        Common.save(state);
    }

    static void restore(Common.State state) {
        state.epoch = state.saved.get("epoch");
        state.token = state.saved.get("token");
        state.seal = state.saved.get("seal");
        state.held = true;
    }
}
