import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import pytest  # noqa: E402

from retry_storm import simulate, PRIORITY, BACKOFF  # noqa: E402
from cohort import shock_for, run_unit  # noqa: E402
import run_extension  # noqa: E402


def test_steady_state_has_no_retries():
    out = simulate(35, 40, 4, 50)
    assert out["useful_acks"][10:] == [35] * 40
    assert out["all_acks"][10:] == [35] * 40
    assert max(out["pending"]) == 70


def test_large_shock_storms_under_fifo_and_recovers_under_priority():
    shock = (20, 36, 20)
    assert simulate(35, 40, 4, 200, shock=shock)["pending"][-1] > 1000
    assert simulate(35, 40, 4, 200, shock=shock, queue=PRIORITY)["pending"][-1] == 70


def test_backoff_doubles_until_cap():
    out = simulate(0, 1, 4, 40, shock=(0, 1, 1), retry=BACKOFF, backoff_cap=8)
    assert out["pending"][-1] == 0


def test_seeded_runs_repeat():
    a = run_unit(3, shock_for(3))
    b = run_unit(3, shock_for(3))
    assert a == b


def test_cohort_and_dev_seeds_disjoint():
    assert not set(run_extension.COHORT_SEEDS) & set(range(9000, 9020))


def test_wilson_all_success_floor():
    assert run_extension.wilson_lower(35, 35) >= 0.90
    assert run_extension.wilson_lower(34, 34) < 0.90


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text('{"files": {"PROTOCOL.md": "0"}}')
    with pytest.raises(SystemExit):
        run_extension.main()


def test_open_new_refuses_overwrite(tmp_path):
    target = tmp_path / "x.json"
    target.write_text("{}")
    with pytest.raises(FileExistsError):
        run_extension.integrity.open_new(str(target))


def _unit(fifo_rec, pri_rec, pri_pend, bo_pend, bo_rec=True):
    def arm(rec, pend):
        return {"recovered": rec, "mean_pending_post": pend, "original_share_50_after_shock": 0.875, "useful_acks_post_mean": 35}
    return {"fifo": arm(fifo_rec, 0), "priority": arm(pri_rec, pri_pend), "backoff": arm(False, 0),
            "backoff_uncapped": arm(bo_rec, bo_pend)}


def test_analyse_verdicts():
    sup = [_unit(False, True, 70, 500) for _ in range(40)]
    assert run_extension.analyse(sup)["verdict"].startswith("supported")
    part = [_unit(False, True, 500, 70) for _ in range(40)]
    assert run_extension.analyse(part)["verdict"].startswith("partly")
    few = [_unit(False, True, 70, 500) for _ in range(20)]
    assert run_extension.analyse(few)["verdict"].startswith("inconclusive")
    tie = [_unit(False, True, 70, 70) for _ in range(40)]
    assert run_extension.analyse(tie)["verdict"].startswith("inconclusive: 0 discordant")
