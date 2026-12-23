"""tree-sitter stays capped below 0.26 (#1151) and its C# grammar too (#1422)."""

import re
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.version import Version

SETUP = Path(__file__).resolve().parents[2] / "setup.py"


@pytest.mark.parametrize(
    ("package", "allowed"),
    [("tree-sitter", ["0.25.2"]), ("tree-sitter-c-sharp", ["0.23.0", "0.24.0", "0.25.0"])],
)
def test_the_requirement_is_capped_below_0_26(package: str, allowed: list[str]) -> None:
    """The pin is read from setup.py, not importlib.metadata: an editable install's metadata is
    frozen at install time and would not see a worktree's edit.
    """
    specs = re.findall(rf'^\s*"({package}[<>=!~][^"]*)"', SETUP.read_text(), re.M)
    assert len(specs) == 1, specs
    spec = Requirement(specs[0]).specifier
    assert all(spec.contains(Version(version)) for version in allowed)
    assert not spec.contains(Version("0.26.0"))
