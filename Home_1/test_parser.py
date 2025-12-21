import subprocess
import json
import sys
from pathlib import Path

BASE = Path(__file__).parent.parent

def run(cfg):
    result = subprocess.run(
        [sys.executable, "config_lang.py", "-i", cfg],
        cwd=BASE,
        capture_output=True,
        text=True
    )
    assert result.returncode == 0
    return json.loads(result.stdout)

def test_numbers():
    cfg = BASE / "examples/network.cfg"
    data = run(cfg)
    assert data["ADDRESS"] == 3232235777

def test_nested_tables():
    cfg = BASE / "examples/game.cfg"
    data = run(cfg)
    assert data["PLAYER"]["HP"] == 100

def test_constants():
    cfg = BASE / "examples/space.cfg"
    data = run(cfg)
    assert data["ENGINE"]["FUEL_CAPACITY"] == 1000
