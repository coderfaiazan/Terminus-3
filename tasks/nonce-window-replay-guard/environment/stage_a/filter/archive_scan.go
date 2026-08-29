package filter

import (
	"path/filepath"

	"cryptoalign/lib"
)

func archive_scan(root string) ([]string, error) {
	rows, err := lib.LoadTSV(filepath.Join(lib.EnvRoot, "stage_a/index/node_pairs.tsv"))
	if err != nil {
		return nil, err
	}
	var out []string
	for i, cols := range rows {
		if i == 0 || len(cols) < 2 {
			continue
		}
		out = append(out, cols[1])
	}
	return out, nil
}

func ArchiveScan(root string) ([]string, error) {
	return archive_scan(root)
}
