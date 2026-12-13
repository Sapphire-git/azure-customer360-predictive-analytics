"""Offline structural checks for disabled Azure deployment artifacts."""
import json
from pathlib import Path

ROOT = Path(__file__).parent

def validate_adf():
    pipeline = json.loads((ROOT/"azure/adf/pipeline/CustomerArrival.json").read_text())
    props = pipeline["properties"]
    assert set(props["parameters"]) == {"feed","sequence","batch","backfill","cutoff"}
    steps = props["activities"]
    assert [x["name"] for x in steps] == ["LookupManifest","ValidateChecksum","CopyBinary","Reconcile","CommitCursor"]
    for index, step in enumerate(steps):
        if index:
            assert step["dependsOn"] == [{"activity": steps[index-1]["name"], "dependencyConditions": ["Succeeded"]}]
    assert steps[-1]["policy"]["retry"] == 0
    assert "DO_NOT_DEPLOY_FROM_CI" in props["annotations"]
    linked = json.loads((ROOT/"azure/adf/linkedService/CustomerLake.json").read_text())
    assert linked["properties"]["type"] == "AzureBlobFS"
    assert "accountKey" not in json.dumps(linked)
    dataset = json.loads((ROOT/"azure/adf/dataset/BinaryLakePath.json").read_text())
    assert dataset["properties"]["type"] == "Binary"
    return {"pipeline": pipeline["name"], "activities": len(steps), "enabled": False}

def validate_infra():
    source=(ROOT/"infra/main.bicep").read_text()
    params=json.loads((ROOT/"infra/main.parameters.example.json").read_text())
    assert "param deploy bool = false" in source
    assert source.count("if (deploy)") == 2
    assert "allowBlobPublicAccess: false" in source
    assert source.count("publicNetworkAccess: 'Disabled'") == 2
    assert "SystemAssigned" in source
    assert params["parameters"]["deploy"]["value"] is False
    assert not list(ROOT.glob("**/*.tfstate"))
    return {"resources":2,"deploymentEnabled":False}

def validate_governance():
    spec=json.loads((ROOT/"governance/catalog.json").read_text())
    assets={x["name"]:x for x in spec["assets"]}
    assert len(assets)==6
    assert all(x["owner"] and x["classification"] and x["retentionDays"]>0 for x in assets.values())
    assert assets["bronze.crm"]["classification"]=="Restricted"
    assert assets["serving.churn_scores"]["classification"]=="Restricted"
    assert spec["roles"]["bi-reader"]=={"read":["semantic.customer_intelligence"],"write":[]}
    for source,target in spec["lineage"]:
        assert source in assets and target in assets
    assert spec["purview"]["manualLineageForPython"] is True
    return {"assets":len(assets),"edges":len(spec["lineage"]),"roles":len(spec["roles"])}

if __name__ == "__main__":
    print(validate_adf(), validate_infra(), validate_governance())
