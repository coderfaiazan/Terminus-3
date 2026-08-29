package main

import (
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"

	"cryptoalign/lib"
	"cryptoalign/stage_a/filter"
	"cryptoalign/stage_d/harness"
	"cryptoalign/stage_d/link"
)

func main() {
	scenario := ""
	for i := 1; i < len(os.Args); i++ {
		if os.Args[i] == "--scenario" && i+1 < len(os.Args) {
			scenario = os.Args[i+1]
		}
	}
	if scenario == "" {
		fmt.Fprintln(os.Stderr, "usage: exec --scenario <id>")
		os.Exit(2)
	}
	scenarioKey := strings.ReplaceAll(scenario, "-", "_")
	scenarioEnv := filepath.Join(lib.EnvRoot, "stage_d/scenarios", scenarioKey+".env")
	kv, err := lib.ReadKV(scenarioEnv)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if err := harness.RunSequence(scenarioEnv); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	phase, err := harness.CurrentPhase(scenarioEnv)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fixtureDir := filepath.Join(lib.EnvRoot, kv["FIXTURE_DIR"])
	lagRows, _ := lib.LoadRows(filepath.Join(fixtureDir, "lag_rows.tsv"))
	freshRows, _ := lib.LoadRows(filepath.Join(fixtureDir, "fresh_rows.tsv"))
	laneMap := map[string]struct {
		lag   lib.Row
		fresh lib.Row
	}{}
	for _, row := range lagRows {
		entry := laneMap[row.LaneID]
		entry.lag = row
		laneMap[row.LaneID] = entry
	}
	for _, row := range freshRows {
		entry := laneMap[row.LaneID]
		entry.fresh = row
		laneMap[row.LaneID] = entry
	}
	var lanes []string
	for lane := range laneMap {
		lanes = append(lanes, lane)
	}
	sort.Strings(lanes)
	var shards []lib.LaneVerdict
	var digests []string
	for _, lane := range lanes {
		entry := laneMap[lane]
		decryptTok := verdictToken(evalLaneDecrypt(entry, phase))
		auditTok := verdictToken(evalLaneAudit(entry, phase))
		digest := lib.StampDigest(lane, decryptTok, auditTok)
		digests = append(digests, digest)
		shards = append(shards, lib.LaneVerdict{
			LaneID:         lane,
			DecryptVerdict: decryptTok,
			AuditVerdict:   auditTok,
			StampDigest:    digest,
		})
	}
	report := lib.AuthReport{
		Scenario:   kv["SCENARIO_ID"],
		Phase:      fmt.Sprintf("%d", phase),
		GraceWidth: harness.GraceWidth(),
		Shards:     shards,
		PairDigest: lib.PairDigest(digests),
	}
	outPath := "/app/output/auth_report.json"
	if err := os.MkdirAll("/app/output", 0o755); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if err := lib.WriteReport(outPath, report); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func evalLaneDecrypt(entry struct {
	lag   lib.Row
	fresh lib.Row
}, phase uint64) bool {
	lagOK := !link.ApplyStepC(entry.lag.Seq, phase)
	freshOK := link.ApplyStepC(entry.fresh.Seq, phase)
	return lagOK && freshOK
}

func evalLaneAudit(entry struct {
	lag   lib.Row
	fresh lib.Row
}, phase uint64) bool {
	lagOK := !filter.CommitPhaseD(entry.lag.Stamp, phase)
	freshOK := filter.CommitPhaseD(entry.fresh.Stamp, phase)
	return lagOK && freshOK
}

func verdictToken(ok bool) string {
	if ok {
		return "accept"
	}
	return "reject"
}
