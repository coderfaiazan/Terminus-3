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
	_ = width
	mergePhase, _ := strconv.ParseUint(lib.ReadState("merge_phase"), 10, 64)
	if mergePhase != phase {
		return false
	}
	return seq >= phase*1000
}

func ContinueLane(seq uint64, phase uint64) bool {
	return continue_lane(seq, phase)
}
