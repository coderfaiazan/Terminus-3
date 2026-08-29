package coord

import (
	"fmt"
	"os"
	"path/filepath"
	"strconv"

	"cryptoalign/lib"
)

func reconcile_b(phase uint64, hi uint64) error {
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_k/tables/bound_rows.tsv"))
	if err != nil {
		return err
	}
	phaseRows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_k/tables/phase_map.tsv"))
	if err != nil {
		return err
	}
	var floorSeed uint64
	for i, cols := range phaseRows {
		if i == 0 || len(cols) < 3 {
			continue
		}
		var id uint64
		fmt.Sscanf(cols[0], "%d", &id)
		if id == phase {
			fmt.Sscanf(cols[1], "%d", &floorSeed)
			break
		}
	}
	if hi > 0 && hi+1 > floorSeed {
		floorSeed = hi + 1
	}
	var out []string
	out = append(out, "lane_id\tphase_lo\tphase_hi\tseq_floor\tseq_ceil")
	for i, cols := range rows {
		if i == 0 || len(cols) < 5 {
			continue
		}
		var phaseHi uint64
		fmt.Sscanf(cols[2], "%d", &phaseHi)
		if phaseHi != phase {
			out = append(out, fmt.Sprintf("%s\t%s\t%s\t%s\t%s", cols[0], cols[1], cols[2], cols[3], cols[4]))
			continue
		}
		out = append(out, fmt.Sprintf("%s\t%s\t%s\t%d\t%s", cols[0], cols[1], cols[2], floorSeed, cols[4]))
	}
	path := filepath.Join(lib.StateDir, "bound_rows.tsv")
	if err := os.WriteFile(path, []byte(fmt.Sprintf("%s\n", joinLines(out))), 0o644); err != nil {
		return err
	}
	return lib.WriteState("merge_phase", strconv.FormatUint(phase, 10))
}

func joinLines(lines []string) string {
	buf := ""
	for i, line := range lines {
		if i > 0 {
			buf += "\n"
		}
		buf += line
	}
	return buf
}

func ReconcileB(phase uint64, hi uint64) error {
	return reconcile_b(phase, hi)
}
