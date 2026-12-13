"""Run trusted repository notebook cells in isolated Python processes, offline."""
import json
import os
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    paths = sorted(Path(".").glob("[0-9][0-9]_*.ipynb"))
    if not sys.argv[1:] and [int(p.name[:2]) for p in paths] != list(range(1,11)):
        raise ValueError("incomplete notebook set")
    for path in paths:
        if sys.argv[1:] and path.name[:2] not in sys.argv[1:]:
            continue
        cells = json.loads(path.read_text())["cells"]
        code = "\n\n".join("".join(c["source"]) for c in cells if c["cell_type"]=="code")
        if "assert " not in code or "plt." not in code:
            raise ValueError(path)
        subprocess.run([sys.executable,"-c",code],check=True,
                       env=dict(os.environ,MPLBACKEND="Agg"))
        print("PASS",path,flush=True)
