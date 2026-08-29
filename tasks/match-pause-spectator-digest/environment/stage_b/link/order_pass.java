class order_pass {
    static void apply_step_c(Common.State state) {
        if (!state.held) {
            state.epoch = "epoch-8";
            state.token = "clock-8";
            state.seal = "seal-8";
        }
    }
}
