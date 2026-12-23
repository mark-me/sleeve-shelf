"""Tests for the GitHub workflows: a key given twice makes GitHub refuse the whole file."""

from pathlib import Path

import pytest
import yaml

GITHUB = Path(__file__).parents[1] / ".github"


class _EachKeyOnce(yaml.SafeLoader):
    """Reads YAML as GitHub does: a key may be there once, where PyYAML itself lets the last one win."""

    def construct_mapping(self, node, deep=False):
        keys = [self.construct_object(key, deep=True) for key, _value in node.value]
        twice = {key for key in keys if keys.count(key) > 1}
        if twice:
            raise yaml.constructor.ConstructorError(None, None, f"given twice: {twice}", node.start_mark)
        return super().construct_mapping(node, deep)


@pytest.mark.parametrize("path", sorted(GITHUB.rglob("*.yml")), ids=lambda path: str(path.relative_to(GITHUB)))
def test_no_key_is_given_twice(path):
    assert yaml.load(path.read_text(encoding="utf-8"), _EachKeyOnce)
