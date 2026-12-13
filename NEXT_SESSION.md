# Post-deadline acceptance queue
The scheduled build is closed with a verified partial handoff. Do not schedule more implementation solely to increase commit count.
1. In an authorized free local or Colab runtime, install compatible PySpark and Delta packages and JVM artifacts. Execute notebook 04's native branch, transaction recovery, distributed SCD correction and equality against the Python reference.
2. Install MLflow locally. Run tracking.py against a disposable model directory, retrieve both artifacts and compare the logged payload with the local registry.
3. Open notebooks 01–10 in Colab and record confirmed runtime versions and outputs. The current evidence is local notebook-cell execution.
4. Validate Bicep and ADF JSON with current Microsoft tooling without deploying. Then validate Synapse SQL and the semantic model in authorized sandboxes.
5. Close gates 3, 4, 7 and 10 only after their stated evidence exists. Preserve the current verified release until then.
