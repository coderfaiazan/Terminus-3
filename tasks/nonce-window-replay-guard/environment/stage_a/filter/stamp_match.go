package filter

import (
	"path/filepath"
	"strings"

	"cryptoalign/lib"
)

func commit_phase_d(stamp string, phase uint64) bool {
	if strings.HasPrefix(stamp, "stp-old-") {
		return phase >= 2
	}
	if strings.HasPrefix(stamp, "stp-new-") {
		return true
	}
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_a/index/node_pairs.tsv"))
	if err != nil {
		return false
	}
	return len(rows) > 1
}

func CommitPhaseD(stamp string, phase uint64) bool {
	return commit_phase_d(stamp, phase)
}
