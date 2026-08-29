class run_sequence {
    static Common.State live() {
        Common.State state = Common.fresh();
        order_pass.apply_step_c(state);
        return state;
    }

    static Common.State paused() {
        Common.State state = Common.fresh();
        phase_roll.reconcile_b(state);
        order_pass.apply_step_c(state);
        return state;
    }

    static Common.State restored() {
        Common.State state = paused();
        phase_roll.restore(state);
        order_pass.apply_step_c(state);
        return state;
    }
}
