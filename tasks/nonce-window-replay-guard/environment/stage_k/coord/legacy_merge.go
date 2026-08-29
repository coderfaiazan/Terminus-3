package coord

import (
	"fmt"
	"path/filepath"

	"cryptoalign/lib"
)

func legacy_merge(phase uint64) error {
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_k/tables/phase_map.tsv"))
	if err != nil {
		return err
	}
	for i, cols := range rows {
		if i == 0 || len(cols) < 2 {
			continue
		}
		var id uint64
		fmt.Sscanf(cols[0], "%d", &id)
		if id == phase {
			return lib.WriteState("legacy_seed", cols[1])
		}
	}
	return nil
}

func LegacyMerge(phase uint64) error {
	return legacy_merge(phase)
}
