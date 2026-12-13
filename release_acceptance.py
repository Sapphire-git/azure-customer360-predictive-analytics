"""Deterministic section-19 inventory and offline release evidence."""
import json
import re
from pathlib import Path
from validate_azure import validate_adf, validate_infra, validate_governance

ROOT=Path(__file__).parent
REQUIRED=[
 "README.md","ARCHITECTURE.md","DATA.md","MODEL_CARD.md","POWERBI.md","OPERATIONS.md",
 "PRESENTATION.md","RESUME.md","PROJECT_LEARNING_GUIDE.md","synapse.sql","measures.dax",
 "bronze.py","silver.py","gold.py","features.py","model.py","serving.py","controls.py",
 "azure/adf/pipeline/CustomerArrival.json","infra/main.bicep","governance/catalog.json"
]

def inspect():
    missing=[name for name in REQUIRED if not (ROOT/name).is_file()]
    notebooks=sorted(ROOT.glob("[0-9][0-9]_*.ipynb"))
    assert len(notebooks)==10
    for path in notebooks:
        doc=json.loads(path.read_text())
        assert doc["nbformat"]==4
        joined="\n".join("".join(cell["source"]) for cell in doc["cells"])
        context="".join(doc["cells"][0]["source"])
        assert len(context)>80 and context.startswith("# ")
        assert "Databricks" in joined
        assert "assert " in joined
    guide=(ROOT/"PROJECT_LEARNING_GUIDE.md").read_text()
    questions=len(re.findall(r"^\d+\. .+\?",guide,re.M))
    assert questions>=30
    assert not missing
    return {
      "requiredArtifacts":len(REQUIRED),"notebooks":len(notebooks),"interviewQAs":questions,
      "adf":validate_adf(),"infra":validate_infra(),"governance":validate_governance(),
      "nativeRuntimeGaps":["pyspark/delta","mlflow","azure services","power bi desktop"]
    }

if __name__=="__main__":
    print(json.dumps(inspect(),indent=2))
