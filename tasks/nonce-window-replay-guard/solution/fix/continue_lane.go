package coord

import (
	"fmt"
	"path/filepath"
	"strconv"

	"cryptoalign/lib"
)

func continue_lane(seq uint64, phase uint64) bool {
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_k/tables/grace_rows.tsv"))
	if err != nil || len(rows) < 2 {
		return false
	}
	var width uint64
	fmt.Sscanf(rows[1][1], "%d", &width)
	mergePhase, _ := strconv.ParseUint(lib.ReadState("merge_phase"), 10, 64)
	if mergePhase != phase {
		return false
	}
	tablePath := filepath.Join(lib.StateDir, "bound_rows.tsv")
	if _, err := lib.LoadTSV(tablePath); err != nil {
		tablePath = filepath.Join(lib.EnvRoot, "stage_k/tables/bound_rows.tsv")
	}
	boundRows, err := lib.LoadTSV(tablePath)
	if err != nil {
		return false
	}
	for i, cols := range boundRows {
		if i == 0 || len(cols) < 5 {
			continue
		}
		var phaseHi, floor uint64
		fmt.Sscanf(cols[2], "%d", &phaseHi)
		fmt.Sscanf(cols[3], "%d", &floor)
		if phaseHi != phase {
			continue
		}
		if width == 0 {
			return false
		}
		if seq+width >= floor && seq < floor {
			return true
		}
	}
	return false
}

func ContinueLane(seq uint64, phase uint64) bool {
	return continue_lane(seq, phase)
}
