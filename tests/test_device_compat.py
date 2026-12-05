"""christmas.py has to be accepted by the MicroPython compiler, not just CPython."""

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "christmas.py"


def test_script_cross_compiles(tmp_path):
    compiled = tmp_path / "christmas.mpy"

    result = subprocess.run(
        [sys.executable, "-m", "mpy_cross", "-o", str(compiled), str(SCRIPT)],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert compiled.stat().st_size > 0
