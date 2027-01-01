"""The proof. Every weakness must open on the breakable build and hold on the fixed one."""

import pytest

from glasshouse.attacks import CHECKS, HttpClient
from glasshouse.weaknesses import ALL


@pytest.mark.parametrize("weakness", ALL, ids=[w.id for w in ALL])
def test_breakable_is_vulnerable(servers, weakness):
    s = servers["breakable"]
    check = CHECKS[weakness.id]
    args = (HttpClient(s["base"]),) + ((s["db"],) if weakness.id == "GH-13" else ())
    worked, evidence = check(*args)
    assert worked is True, f"{weakness.id} should be exploitable on breakable: {evidence}"


@pytest.mark.parametrize("weakness", ALL, ids=[w.id for w in ALL])
def test_fixed_holds(servers, weakness):
    s = servers["fixed"]
    check = CHECKS[weakness.id]
    args = (HttpClient(s["base"]),) + ((s["db"],) if weakness.id == "GH-13" else ())
    worked, evidence = check(*args)
    assert worked is False, f"{weakness.id} should be blocked on fixed: {evidence}"
