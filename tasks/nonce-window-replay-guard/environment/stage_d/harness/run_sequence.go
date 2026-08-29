package harness

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strconv"

	"cryptoalign/lib"
	"cryptoalign/stage_k/coord"
)

func RunSequence(scenarioEnv string) error {
	if err := lib.EnsureStateDir(); err != nil {
		return err
	}
	kv, err := lib.ReadKV(scenarioEnv)
	if err != nil {
		return err
	}
	fixtureDir := filepath.Join(lib.EnvRoot, kv["FIXTURE_DIR"])
	partial, err := lib.LoadPartialState(filepath.Join(fixtureDir, "partial_state.json"))
	if err != nil {
		return err
	}
	phase := partial["current_phase"]
	hi := partial["hi_mark"]
	if err := coord.ReconcileB(phase, hi); err != nil {
		return err
	}
	state := map[string]uint64{
		"prior_phase":   partial["prior_phase"],
		"current_phase": phase,
		"hi_mark":       hi,
	}
	data, _ := json.Marshal(state)
	return os.WriteFile(filepath.Join(lib.StateDir, "partial.json"), data, 0o644)
}

func CurrentPhase(scenarioEnv string) (uint64, error) {
	kv, err := lib.ReadKV(scenarioEnv)
	if err != nil {
		return 0, err
	}
	fixtureDir := filepath.Join(lib.EnvRoot, kv["FIXTURE_DIR"])
	partial, err := lib.LoadPartialState(filepath.Join(fixtureDir, "partial_state.json"))
	if err != nil {
		return 0, err
	}
	return partial["current_phase"], nil
}

func GraceWidth() int {
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_k/tables/grace_rows.tsv"))
	if err != nil || len(rows) < 2 {
		return 0
	}
	width, _ := strconv.Atoi(rows[1][1])
	return width
}
