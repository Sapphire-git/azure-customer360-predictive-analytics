# Integration handoff · 13 Dec 2026
**Partial release** — five of ten gates verified. No Azure deployment, production claims or cloud runtime calls. Local tests cover the reference path. Optional technologies need separate acceptance.

## Rebuild from a clean checkout
Use Python 3.12 with requirements.txt packages and matplotlib 3.10.8 already available. For an offline wheelhouse use python -m pip install --no-index --find-links=/path/to/wheels -r requirements.txt. The repository does not distribute third-party binaries.

1. From the repository root run bash verify.sh. It creates temporary data, validates the portfolio and rejects an injected error.
2. Run python check_notebooks.py. Each trusted notebook runs in a separate Python process. This checks cells without a Jupyter server. Notebook 04 explicitly reports a skipped native branch when local_spark is absent.
3. To retain the release, run python model.py data/review, python serving.py data/review data/release and python controls.py data/release in order. Choose unused paths. Inspect evaluation.json and portfolio.csv.
4. Review DATA.md and MODEL_CARD.md alongside POWERBI.md. Compare the October and terminal snapshots only at matching dates.

## Section 19 inventory
| Deliverable | Evidence | Boundary |
|---|---|---|
| GitHub, architecture and flows | README.md, ARCHITECTURE.md | Two Mermaid diagrams |
| Offline pipeline | verify.sh, bronze.py, silver.py | SQLite tested, native Delta open |
| Notebooks | 01–10 at root | Local cells only, Colab unverified |
| Identity, Customer 360 and features | silver.py, gold.py, features.py | Explicit identity audit, in-memory Gold |
| ML training and evaluation | model.py, evaluation.json, MODEL_CARD.md | Local models, MLflow run pending |
| Batch predictions | serving.py, controls.py | Synthetic snapshot only |
| Analytical SQL | local.sql, synapse.sql | SQLite executed, serverless static |
| Semantic model and DAX | POWERBI.md, measures.dax | Design only, no PBIX |
| Deployment | deployment.json, OPERATIONS.md | Disabled project contract, not deployable IaC |
| Quality, tests and recovery | DATA.md, test_*.py, verify.sh, OPERATIONS.md | Local CI only |
| Presentation and resume | PRESENTATION.md, RESUME.md | Markdown slides and project bullets |
| Rebuild and interviews | PROJECT_LEARNING_GUIDE.md | 31 numbered Q&As |

## Outstanding acceptance
Gates 3 and 4 require a local Spark session with compatible Delta Python and JVM libraries, transaction recovery, distributed SCD correction and equality checks against the reference. Gate 7 needs an actual local MLflow run with artifact retrieval. Gate 9 needs supported service configuration validation, IaC and deployment integration preparation. Gate 10 requires every mandatory offline gate from a fresh checkout. No optional skip counts as completion.
