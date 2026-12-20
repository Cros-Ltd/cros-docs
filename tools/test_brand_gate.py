"""Tests for the brand gate tools/brand-gate.sh."""

import subprocess
from pathlib import Path

GATE = Path(__file__).with_name("brand-gate.sh")


def run_gate(*targets):
    return subprocess.run(
        ["bash", str(GATE), *(str(t) for t in targets)],
        capture_output=True,
        text=True,
    )


def test_detects_forbidden_term(tmp_path):
    (tmp_path / "f.txt").write_text("uses aurade here\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 1
    assert "f.txt" in proc.stdout


def test_git_never_scanned(tmp_path):
    dotgit = tmp_path / ".git"
    dotgit.mkdir()
    (dotgit / "blob").write_text("aurade pacman archlinux chromiumos-ash\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0
    assert proc.stdout == ""


def test_credit_line_allowed(tmp_path):
    (tmp_path / "f.txt").write_text(
        "derived from AuraDE (https://github.com/Cam396/aurade), by Cam396.\n"
    )
    proc = run_gate(tmp_path)
    assert proc.returncode == 0
    assert proc.stdout == ""


def test_ignore_file_skips_listed(tmp_path):
    (tmp_path / ".brand-gate-ignore").write_text("skipped.txt\n")
    (tmp_path / "skipped.txt").write_text("aurade here\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0


def test_ignore_file_glob(tmp_path):
    (tmp_path / ".brand-gate-ignore").write_text("gen/*.txt\n")
    gen = tmp_path / "gen"
    gen.mkdir()
    (gen / "a.txt").write_text("pacman here\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0


def test_ignore_file_does_not_clear_others(tmp_path):
    (tmp_path / ".brand-gate-ignore").write_text("skipped.txt\n")
    (tmp_path / "skipped.txt").write_text("aurade here\n")
    (tmp_path / "real.txt").write_text("aurade here\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 1
    assert "real.txt" in proc.stdout
    assert "skipped.txt" not in proc.stdout


def test_subrepo_ignore_when_parent_scanned(tmp_path):
    repo = tmp_path / "repo-a"
    tools = repo / "tools"
    tools.mkdir(parents=True)
    (repo / ".brand-gate-ignore").write_text("tools/x.py\n")
    (tools / "x.py").write_text("archlinux here\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0


def test_from_preserved(tmp_path):
    (tmp_path / "c.patch").write_text("From: Cam396 <x@aurade>\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0
