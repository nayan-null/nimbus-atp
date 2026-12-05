from pathlib import Path
from algorithms.registry import discover_algorithms

GOOD = '''
from algorithms.base import QueueAlgorithm
from algorithms.fifo import FIFO          # imported class: must NOT be registered from this file
class Mine(QueueAlgorithm):
    name = "Mine"; description = "d"
    def add_ticket(self, t, now): pass
    def next_ticket(self, a, now): return None
    def queue_snapshot(self, now): return []
'''
def test_builtins_discovered():
    algos, errors = discover_algorithms(Path("algorithms"))
    assert {"FIFO", "Strict Priority", "Priority with Aging", "SLA / Earliest Deadline First", "Shortest Job First"} <= set(algos)
    assert errors == []
def test_only_classes_defined_in_file(tmp_path):
    (tmp_path / "mine.py").write_text(GOOD)
    algos, errors = discover_algorithms(tmp_path)
    assert list(algos) == ["Mine"] and errors == []
def test_underscore_files_skipped(tmp_path):
    (tmp_path / "_template.py").write_text(GOOD)
    assert discover_algorithms(tmp_path) == ({}, [])
def test_syntax_error_reported_not_raised(tmp_path):
    (tmp_path / "broken.py").write_text("def oops(:\n")
    algos, errors = discover_algorithms(tmp_path)
    assert algos == {} and errors[0].file == "broken.py"
def test_missing_method_reported(tmp_path):
    (tmp_path / "half.py").write_text("from algorithms.base import QueueAlgorithm\nclass Half(QueueAlgorithm):\n    name='Half'; description='x'\n")
    algos, errors = discover_algorithms(tmp_path)
    assert "Half" not in algos and "abstract" in errors[0].message.lower()
def test_duplicate_names_reported(tmp_path):
    (tmp_path / "a.py").write_text(GOOD); (tmp_path / "b.py").write_text(GOOD)
    algos, errors = discover_algorithms(tmp_path)
    assert list(algos) == ["Mine"] and any("duplicate" in e.message.lower() for e in errors)

import pytest

_BAD_HEADER = "from algorithms.base import QueueAlgorithm, ParamSpec\n"
_BAD_BODY = '''
class Bad(QueueAlgorithm):
    name = %s; description = "d"
    params = %s
    def add_ticket(self, t, now): pass
    def next_ticket(self, a, now): return None
    def queue_snapshot(self, now): return []
'''
@pytest.mark.parametrize("source", [
    "import sys\nsys.exit(1)\n",
    _BAD_HEADER + _BAD_BODY % ('"Bad"', '[("rate", 1.0)]'),
    _BAD_HEADER + _BAD_BODY % ("5", "[]"),
    _BAD_HEADER + _BAD_BODY % ('"Bad"', 'ParamSpec("x", "float", 1, 0, 2)'),
    _BAD_HEADER + _BAD_BODY % ('"Bad"', '[ParamSpec("x", "float", 5, 0, 1)]'),
    _BAD_HEADER + _BAD_BODY % ('"Bad"', '[ParamSpec("x", "str", 1, 0, 2)]'),
    _BAD_HEADER + _BAD_BODY % ('"Bad"', '[ParamSpec("x", "float", "a", 0, 2)]'),
    _BAD_HEADER + _BAD_BODY % ('"Bad"', '[ParamSpec("x", "int", 1, 0, 2), ParamSpec("x", "int", 1, 0, 2)]'),
    _BAD_HEADER + _BAD_BODY % ('""', "[]"),
], ids=["sys_exit", "tuple_params", "int_name", "params_not_list", "default_out_of_range",
        "bad_type", "non_numeric", "duplicate_spec", "empty_name"])
def test_bad_plugin_rejected_with_one_error(tmp_path, source):
    (tmp_path / "bad.py").write_text(source)
    algos, errors = discover_algorithms(tmp_path)
    assert algos == {} and len(errors) == 1 and errors[0].file == "bad.py"
