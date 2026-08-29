package link

import (
	"fmt"
	"path/filepath"

	"cryptoalign/lib"
	"cryptoalign/stage_k/coord"
)

func apply_step_c(seq uint64, phase uint64) bool {
	tablePath := filepath.Join(lib.StateDir, "bound_rows.tsv")
	if _, err := lib.LoadTSV(tablePath); err != nil {
		tablePath = filepath.Join(lib.EnvRoot, "stage_k/tables/bound_rows.tsv")
	}
	rows, err := lib.LoadTSV(tablePath)
	if err != nil {
		return false
	}
	for i, cols := range rows {
		if i == 0 || len(cols) < 5 {
			continue
		}
		var phaseHi, floor, ceil uint64
		fmt.Sscanf(cols[2], "%d", &phaseHi)
		fmt.Sscanf(cols[3], "%d", &floor)
		fmt.Sscanf(cols[4], "%d", &ceil)
		if phaseHi != phase {
			continue
		}
		if seq >= floor && seq <= ceil {
			return true
		}
		if coord.ContinueLane(seq, phase) {
			return true
		}
	}
	return false
}

func ApplyStepC(seq uint64, phase uint64) bool {
	return apply_step_c(seq, phase)
}
