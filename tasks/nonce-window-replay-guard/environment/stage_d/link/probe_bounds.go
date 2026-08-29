package link

import (
	"fmt"
	"path/filepath"

	"cryptoalign/lib"
)

func probe_bounds(seq uint64, phase uint64) string {
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_k/tables/bound_rows.tsv"))
	if err != nil {
		return "unknown"
	}
	for i, cols := range rows {
		if i == 0 || len(cols) < 5 {
			continue
		}
		var phaseHi uint64
		fmt.Sscanf(cols[2], "%d", &phaseHi)
		if phaseHi == phase {
			return fmt.Sprintf("%s:%s", cols[3], cols[4])
		}
	}
	return "none"
}

func ProbeBounds(seq uint64, phase uint64) string {
	return probe_bounds(seq, phase)
}
