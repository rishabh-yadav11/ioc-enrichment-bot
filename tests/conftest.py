import pytest
import os
from pathlib import Path

@pytest.fixture(autouse=True)
def setup_test_env(tmp_path):
    os.environ["MOCK_MODE"] = "True"
    os.environ["DATA_DIR"] = str(tmp_path / "data")
    if not (tmp_path / "data").exists():
        (tmp_path / "data").mkdir()
