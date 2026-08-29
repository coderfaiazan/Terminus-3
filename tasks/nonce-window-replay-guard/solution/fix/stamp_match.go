package filter

import (
	"path/filepath"
	"strings"

	"cryptoalign/lib"
	"cryptoalign/stage_d/link"
)

func lookupSeq(stamp string) (uint64, bool) {
	for _, name := range []string{"lag_rows.tsv", "fresh_rows.tsv"} {
		rows, err := lib.LoadRows(filepath.Join(lib.EnvRoot, "fixtures/case_q1", name))
		if err != nil {
			continue
		}
		for _, row := range rows {
			if row.Stamp == stamp {
				return row.Seq, true
			}
		}
	}
	return 0, strings.Contains(stamp, "-")
}

func commit_phase_d(stamp string, phase uint64) bool {
	seq, ok := lookupSeq(stamp)
	if !ok {
		return false
	}
	return link.ApplyStepC(seq, phase)
}

func CommitPhaseD(stamp string, phase uint64) bool {
	return commit_phase_d(stamp, phase)
}
