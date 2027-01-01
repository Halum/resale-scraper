"""Each run script gives every product its own fixed FlareSolverr session.
Runs the real scripts with uv, timeout, sleep and find stubbed."""
import os
import pathlib
import shutil
import subprocess

import pytest

DEPLOY = pathlib.Path(__file__).parent.parent / "deploy"
RUN_ALL = ["macbook", "macbookm4", "m2", "m3", "m5", "ipad"]
STUBS = {
    "uv": 'echo "$(basename "$PWD") $3 $FLARESOLVERR_SESSION" >> "$CALLS"',
    "timeout": 'shift 3; exec "$@"',
    "sleep": "exit 0",
    "find": "exit 0",
}


@pytest.mark.parametrize("script,products,platforms", [
    ("run_all.sh", RUN_ALL, ["kleinanzeigen"]),
    ("run_all_vinted.sh", RUN_ALL, ["vinted"]),
    ("run_ssd.sh", ["ssd", "watch", "pixelwatch", "ipad7"], ["kleinanzeigen", "vinted"]),
    ("run_intelmac.sh", ["intelmac", "hdd"], ["kleinanzeigen", "vinted"]),
])
def test_one_session_per_product(tmp_path, script, products, platforms):
    (tmp_path / "deploy").mkdir()
    shutil.copy(DEPLOY / script, tmp_path / "deploy" / script)
    stubs = tmp_path / "bin"
    stubs.mkdir()
    for name, body in STUBS.items():
        (stubs / name).write_text(f"#!/bin/sh\n{body}\n")
        (stubs / name).chmod(0o755)
    for product in products:
        (tmp_path / "products" / product).mkdir(parents=True)
    calls = tmp_path / "calls"
    env = {**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}", "CALLS": str(calls)}

    subprocess.run(["bash", str(tmp_path / "deploy" / script)], env=env, check=True)

    short = {"kleinanzeigen": "klein", "vinted": "vinted"}
    assert calls.read_text().splitlines() == [
        f"{product} {platform}.py {short[platform]}-{product}"
        for product in products for platform in platforms]
