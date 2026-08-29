package lib

import (
	"bufio"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

const EnvRoot = "/app/environment"

var StateDir = filepath.Join("/app/output", ".state")

type Row struct {
	LaneID string
	Seq    uint64
	Stamp  string
}

type LaneVerdict struct {
	LaneID         string `json:"shard_id"`
	DecryptVerdict string `json:"decrypt_verdict"`
	AuditVerdict   string `json:"audit_verdict"`
	StampDigest    string `json:"stamp_digest"`
}

type AuthReport struct {
	Scenario   string        `json:"scenario"`
	Phase      string        `json:"epoch"`
	GraceWidth int           `json:"grace_width"`
	Shards     []LaneVerdict `json:"shards"`
	PairDigest string        `json:"pair_digest"`
}

func EnsureStateDir() error {
	return os.MkdirAll(StateDir, 0o755)
}

func ReadKV(path string) (map[string]string, error) {
	fh, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer fh.Close()
	out := map[string]string{}
	sc := bufio.NewScanner(fh)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		parts := strings.SplitN(line, "=", 2)
		if len(parts) == 2 {
			out[strings.TrimSpace(parts[0])] = strings.TrimSpace(parts[1])
		}
	}
	return out, sc.Err()
}

func LoadTSV(path string) ([][]string, error) {
	fh, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer fh.Close()
	var rows [][]string
	sc := bufio.NewScanner(fh)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" {
			continue
		}
		rows = append(rows, strings.Split(line, "\t"))
	}
	return rows, sc.Err()
}

func LoadRows(path string) ([]Row, error) {
	table, err := LoadTSV(path)
	if err != nil {
		return nil, err
	}
	var out []Row
	for i, cols := range table {
		if i == 0 {
			continue
		}
		if len(cols) < 3 {
			continue
		}
		var seq uint64
		fmt.Sscanf(cols[1], "%d", &seq)
		out = append(out, Row{LaneID: cols[0], Seq: seq, Stamp: cols[2]})
	}
	return out, nil
}

func WriteState(key, value string) error {
	path := filepath.Join(StateDir, "runtime.env")
	var lines []string
	if data, err := os.ReadFile(path); err == nil {
		for _, line := range strings.Split(string(data), "\n") {
			if line == "" || strings.HasPrefix(line, key+"=") {
				continue
			}
			lines = append(lines, line)
		}
	}
	lines = append(lines, fmt.Sprintf("%s=%s", key, value))
	return os.WriteFile(path, []byte(strings.Join(lines, "\n")+"\n"), 0o644)
}

func ReadState(key string) string {
	data, err := os.ReadFile(filepath.Join(StateDir, "runtime.env"))
	if err != nil {
		return ""
	}
	for _, line := range strings.Split(string(data), "\n") {
		parts := strings.SplitN(line, "=", 2)
		if len(parts) == 2 && parts[0] == key {
			return parts[1]
		}
	}
	return ""
}

func StampDigest(laneID, decryptTok, auditTok string) string {
	sum := sha256.Sum256([]byte(laneID + ":" + decryptTok + ":" + auditTok))
	return hex.EncodeToString(sum[:])
}

func PairDigest(digests []string) string {
	cp := append([]string(nil), digests...)
	sort.Strings(cp)
	sum := sha256.Sum256([]byte(strings.Join(cp, ";")))
	return hex.EncodeToString(sum[:])
}

func WriteReport(path string, report AuthReport) error {
	data, err := json.MarshalIndent(report, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, data, 0o644)
}

func LoadPartialState(path string) (map[string]uint64, error) {
	fh, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer fh.Close()
	var raw map[string]uint64
	if err := json.NewDecoder(fh).Decode(&raw); err != nil {
		return nil, err
	}
	return raw, nil
}
