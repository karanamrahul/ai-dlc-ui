# Experiment artifacts (2026-12-11)

- `kernel-version.txt` — torvalds/linux v7.4-rc6 SHA
- `kunit-wifi-summary.txt` / `kunit-wifi-suites.txt` — UML KUnit results (146 pass / 0 fail)
- `seams-refined.json` / `seams-summary.json` — `nm -u` seam scan for ath10k/11k/12k
- `poc-gcov.txt` — gcov summary for the SRNG host PoC

## Live proofs (2026-12-11)

- `live-srng-run.txt` — ath12k SRNG host ASan: 5021 checks, 0 failures
- `live-nss-run.txt` — NSS H2N/N2H host ASan: 16023 checks, 0 failures
- `live-sil-*.txt` / `live-sil-report.md` — Stage 2 CLDI testbed sim: nss_offload_traffic WARN (throughput −7.6%, tx_drops)
