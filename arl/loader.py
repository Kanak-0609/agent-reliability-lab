from pathlib import Path

import yaml

from arl.models import TestSuite


def load_suite(path: str | Path) -> TestSuite:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return TestSuite(**data)
