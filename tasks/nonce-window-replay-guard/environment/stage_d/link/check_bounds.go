package link

import (
	"fmt"
	"path/filepath"

	"cryptoalign/lib"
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
		var floor, ceil uint64
		fmt.Sscanf(cols[3], "%d", &floor)
		fmt.Sscanf(cols[4], "%d", &ceil)
		if seq >= floor && seq <= ceil {
			return true
		}
	}
	return seq > phase*1000
}

func ApplyStepC(seq uint64, phase uint64) bool {
	return apply_step_c(seq, phase)
}
