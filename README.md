# ThermoGuard-ZT
**Physics-Informed Cyber-Physical Security for EV Charging Infrastructure**

[Tiếng Việt](README.vi.md) · 4.0 International Edition · Cosmo Hacks, College+ · Educational simulation only

A student has gone to class. The charging connector heats up while the sensor still reports room temperature. Follow one of four campus bays, see why a simulated charging session paused and tell the duty desk which bay to check. No hardware is controlled. No field validation or fire prevention claim.

![Community view](submission/screenshots/campus-en1440.png)

## Start on Windows 10 or 11
Install Python 3.12 with its launcher. Extract the archive or check out the feature branch. Open the folder and double-click **setup.bat**, then **run.bat**. Visit [the local map](http://127.0.0.1:8000). First installation needs Internet access. The lab runs offline after setup. Stop with Ctrl+C. [Troubleshooting](docs/troubleshooting.md)

1. Pick a bay. EV-04 is the spare. Press **Guided Demo** to follow EV-03. Its sensor stays cool as current flows. Watch the alert and open the attendant instructions. No message is sent.
2. When maintenance becomes available, review the simulated check before confirming. A separate clock button pauses or resumes the whole lab.
3. Open **Engineering View** and show ground truth. Compare A, B and C or open the decision inspector. In Failure case explorer, filter Blind spot and replay a seed. Change EN/VI without restarting.
4. Run **test.bat** for lint, formatting, application and reference tests. Run **benchmark.bat** to regenerate results. See [browser checks](docs/testing.md) and [methodology](docs/benchmark_methodology.md).

![Engineering trace](submission/screenshots/engineering-demo.png)

## Reading the evidence
A uses a measured threshold. B adds a ±6 °C residual. C propagates plausible one-node parameter bounds with a 2 °C allowance. Both require five consistent violations. All include a missing-data timeout. The simulated two-node plant evolves independently under each intervention. Its true temperature is available only for evaluation.

```mermaid
flowchart LR
  P[Plant] --> S[Sensor] --> H[HMAC] --> D[A / B / C] --> C[Controller]
  C -->|I| P
  C --> DB[SQLite]
  P -. T1 .-> E[Evaluation]
  DB --> Web[FastAPI + Chart.js]
  E --> Web
```

**C dT/dt = I²R − G(T − Tₐ)**

| Stress · 800 | A | B | C |
|---|---:|---:|---:|
| 🟠 / 299 | 0 | 22 | 6 |
| ⏱ / 500 | 200 | 398 | 400 |
| S04 · ≥ 57 °C (s) | 568 | 103 | 209 |

🟠 counts false isolations on healthy schedules. ⏱ counts post-onset responses on fault schedules, regardless of diagnosis. The last row compares B and C in the overheating subgroup. Wider tolerance can come at a cost. All three policies missed all 110 blind-spot trials across core and stress. Results are synthetic reproductions. [Report and limitations](docs/benchmark_results.md) · [Assumptions](backend/README.md) · [Architecture](ARCHITECTURE.md)

## Project materials
See [learning modules](learning/00_Bat_dau_tu_dau.md), [submission checklist](submission/SUBMISSION_CHECKLIST.md), [audit](FINAL_AUDIT.md) and [team record](submission/TEAM_CONTRIBUTIONS.md). The team supplied prior materials. OpenAI Codex generated substantial code, tests, SVGs and drafts. Students must verify ownership, dates, understanding and actual contributions. [AI disclosure](submission/AI_DISCLOSURE.md) · [Third-party credits](docs/third_party_credits.md) · [MIT license](LICENSE)
