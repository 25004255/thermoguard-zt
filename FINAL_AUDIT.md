# Release candidate review
Reviewed on Windows. PASS indicates evidence for a scoped check. No certification is implied.

| Criterion | Status | Evidence or remaining work |
|---|---|---|
| Project environment established. | PASS | Python 3.12.14, pip check and Windows setup.bat |
| Provided source documents inspected. | PARTIAL | 3.3 Word text, Evidence Lab, HTML and supplied brief. Complete manual review of every paragraph unverified. |
| Existing repository inspected. | PASS | git ls-remote and initial commit fb16266 |
| Unified technical specification created. | PASS | SPEC.md and linked technical notes |
| Shared Pydantic models implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Four virtual charging points operate. | PASS | tests/test_engine*.py and backend/README.md |
| Independent two-node thermal plant implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Single-node estimator implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Thermal uncertainty envelope implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Mathematical assumptions documented. | PASS | tests/test_engine*.py and backend/README.md |
| Numerical stability checked. | PASS | tests/test_engine*.py and backend/README.md |
| Telemetry authentication implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Missing-data handling implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Signed residual detection implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Independent controller states implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Manual recovery latch implemented. | PASS | tests/test_engine*.py and backend/README.md |
| Eight scenarios operate. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Three comparison policies implemented. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Ground truth remains independent. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Reproducible experiment replay works. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Failure Case Explorer works. | PASS | tests/ui/smoke.py selected and replayed a failure |
| Scientific experiment suite executed. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Genuine experimental outputs generated. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Statistical reporting verified. | PASS | tests/test_benchmark.py, docs/benchmark_results.md and benchmarks/results/manifest.json |
| Sensitivity analysis completed. | PASS | docs/sensitivity_analysis.md |
| Ablation study completed. | PASS | docs/ablation_study.md |
| Backend API works. | PASS | tests/test_api.py |
| SQLite event history works. | PASS | tests/test_api.py |
| Monitoring dashboard works. | PASS | tests/ui/smoke.py and submission/screenshots |
| All essential navigation works. | PASS | tests/ui/smoke.py and submission/screenshots |
| All visible controls have real functionality. | PARTIAL | Key parity, six sizes and critical flows verified. No exhaustive control or linguistic review. |
| Run Demo works. | PASS | tests/ui/smoke.py and submission/screenshots |
| Decision inspector works. | PASS | tests/ui/smoke.py and submission/screenshots |
| English is the default language. | PASS | tests/ui/smoke.py and submission/screenshots |
| Vietnamese localization is complete. | PARTIAL | Key parity, six sizes and critical flows verified. No exhaustive control or linguistic review. |
| Language switching preserves simulation state. | PASS | tests/ui/smoke.py and submission/screenshots |
| Offline application assets available. | PASS | tests/ui/smoke.py and submission/screenshots |
| Automated tests executed. | PASS | Windows test.bat, 60 pytest plus 6 reference tests, Ruff and browser checks |
| Relevant legitimate test failures resolved. | PASS | Windows test.bat, 60 pytest plus 6 reference tests, Ruff and browser checks |
| Visual review performed where available. | PASS | tests/ui/smoke.py and submission/screenshots |
| Real screenshots captured where available. | PASS | tests/ui/smoke.py and submission/screenshots |
| Windows installation scripts created. | PASS | Windows 11, scripts/*.ps1 and root launchers. Setup rerun against installed environment. No second clean Windows host. |
| Windows compatibility tested where available. | PASS | Windows 11, scripts/*.ps1 and root launchers. Setup rerun against installed environment. No second clean Windows host. |
| English README complete. | PASS | README.md and README.vi.md |
| Vietnamese README complete. | PASS | README.md and README.vi.md |
| Technical documentation complete. | PARTIAL | Technical notes and 33 learning files available. Student review and deeper exercises pending. |
| Vietnamese educational package complete. | PARTIAL | Technical notes and 33 learning files available. Student review and deeper exercises pending. |
| 100 defense questions prepared. | PASS | learning/27_100_cau_hoi_phan_bien.md |
| Submission package prepared. | PASS | submission/ drafts, original screenshots and disclosure. Recording remains a team task. |
| AI disclosure prepared. | PASS | submission/ drafts, original screenshots and disclosure. Recording remains a team task. |
| Scientific limitations disclosed. | PASS | KNOWN_LIMITATIONS.md |
| Git commits created. | PASS | git log on feature/international-4 |
| GitHub push verified where authorized. | BLOCKED | No authenticated write access. Workflow authored but remote run unavailable. |
| CI status verified where available. | BLOCKED | No authenticated write access. Workflow authored but remote run unavailable. |
| Final engineering audit completed. | PARTIAL | Self-review and automated tests. Independent external review pending. |
| Community view and Guided Demo | PASS | Chrome, FastAPI, both languages, 24 viewport checks and manual screenshot review |
| Ten-second comprehension | REQUIRES HUMAN PARTICIPATION | docs/usability.md and anonymous interview guide |
| Student contributions, narration, eligibility and submission | REQUIRES HUMAN PARTICIPATION | submission/SUBMISSION_CHECKLIST.md |

## Residual risks
The stress schedules reproduce previously seen results. They are not a new independent validation. The vectorized runner evaluates intervention outcomes without simulating network transport. Live replay checks 11 selected seeds in tests. No physical trials, confirmed interviews, resource profiling on a reference laptop, formal accessibility audit, verified Linux CI, or new holdout. The shared classroom session has no user accounts. A local process can change its state. Automatic refresh shows recent events. Older runs require the audit API and their run IDs.
