import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import run_arm  # noqa: E402


def test_arms_differ_only_in_three_flags():
    a = run_arm.build_config("maml", 1, 5, 12, 120)
    b = run_arm.build_config("mamlpp", 1, 5, 12, 120)
    diff = {k for k in a if a[k] != b[k]} - {"experiment_name"}
    assert diff == {"learnable_per_layer_per_step_inner_loop_learning_rate", "per_step_bn_statistics",
                    "use_multi_step_loss_optimization"}


def test_budget_overrides_and_test_phase_reached():
    c = run_arm.build_config("maml", 2, 5, 12, 120)
    assert (c["total_epochs"], c["total_iter_per_epoch"], c["num_evaluation_tasks"]) == (5, 12, 120)
    assert c["total_epochs_before_pause"] > c["total_epochs"]
    assert c["train_seed"] == 2 and c["val_seed"] == 102
    assert run_arm.build_config("maml", 0, 5, 12, 120)["val_seed"] == 0


def test_eval_run_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_arm.check_mode(False, 1, pkg=str(tmp_path))


def test_eval_run_refuses_dev_seed():
    with pytest.raises(SystemExit, match="development slice"):
        run_arm.check_mode(False, 0)


def test_dev_run_refuses_eval_seed():
    with pytest.raises(SystemExit, match="not a development seed"):
        run_arm.check_mode(True, 3)


def test_eval_run_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "x.txt").write_text("a")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"x.txt": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        run_arm.check_mode(False, 1, pkg=str(tmp_path))


def test_analysis_output_is_never_overwritten(tmp_path, monkeypatch):
    out = tmp_path / "a.json"
    out.write_text("{}")
    base = tmp_path / "pkg" / "results" / "dev"
    base.mkdir(parents=True)
    monkeypatch.setattr(analyze, "PKG", str(tmp_path / "pkg"))
    with pytest.raises(FileExistsError):
        analyze.main(["--split", "dev", "--out", str(out)])


def test_paired_summary_verdicts():
    assert analyze.paired_summary([5.0, 6.0, 7.0])["verdict"] == "MAML++ ahead"
    assert analyze.paired_summary([-5.0, -6.0, -7.0])["verdict"] == "MAML ahead"
    assert analyze.paired_summary([0.1, -0.1, 0.0])["verdict"] == "tie within margin"
    assert analyze.paired_summary([10.0, -10.0, 1.0])["verdict"] == "inconclusive"
    assert analyze.paired_summary([3.0])["verdict"].startswith("inconclusive")


def test_upstream_files_match_pinned_hashes():
    import hashlib
    with open(os.path.join(PKG, "environment", "upstream.sha256")) as f:
        for line in f:
            digest, rel = line.strip().split("  ", 1)
            with open(os.path.join(run_arm.UPSTREAM, rel), "rb") as g:
                assert hashlib.sha256(g.read()).hexdigest() == digest, rel


def test_discordant_floor_blocks_directional_claim():
    assert analyze.paired_summary([4.0, 4.1, 4.2, 4.3, -0.1])["verdict"] == "MAML++ ahead"
    assert analyze.paired_summary([4.0, 4.1, 4.2, -0.1, -0.1, 4.0, 4.1, 4.2, 4.3, 4.4])["verdict"] == "MAML++ ahead"
    assert analyze.paired_summary([3.0, 3.0, 3.0, -0.01, -0.01])["verdict"] != "MAML++ ahead"
