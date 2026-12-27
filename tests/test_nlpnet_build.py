"""Exercise the Docker build step without changing the installed NLPnet."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from text_metrics import config


def test_vendored_nlpnet_builds_with_python_3_integer_offsets(tmp_path):
    pytest.importorskip("Cython")
    vendor = Path(config["NLPNET_DATA_DIR"]).with_name("nlpnet-py3")
    if not vendor.is_dir():
        pytest.skip("source archive for the Docker image is not available")
    package = tmp_path / "nlpnet-py3"
    shutil.copytree(vendor, package, ignore=shutil.ignore_patterns("build", "*.so", "*.c"))
    # The mounted development tree has the original sources. Inside the
    # installed image the patch has already run.
    if "cythonize(" not in (package / "setup.py").read_text(encoding="utf-8"):
        patch = Path(__file__).resolve().parents[1] / "patches" / "nlpnet-py3.patch"
        subprocess.run(["patch", "-p1"], cwd=package, input=patch.read_bytes(), check=True)
    output = tmp_path / "native.c"
    subprocess.run([sys.executable, "-m", "cython", "-3", "-o", str(output),
                    "nlpnet/network.pyx"], cwd=package, check=True)
    assert output.stat().st_size > 0
