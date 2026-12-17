"""Testes do gate de marca tools/brand-gate.sh."""

import subprocess
from pathlib import Path

GATE = Path(__file__).with_name("brand-gate.sh")


def run_gate(*targets):
    return subprocess.run(
        ["bash", str(GATE), *(str(t) for t in targets)],
        capture_output=True,
        text=True,
    )


def test_detecta_termo_proibido(tmp_path):
    (tmp_path / "f.txt").write_text("usa aurade aqui\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 1
    assert "f.txt" in proc.stdout


def test_git_nunca_varrido(tmp_path):
    dotgit = tmp_path / ".git"
    dotgit.mkdir()
    (dotgit / "blob").write_text("aurade pacman archlinux chromiumos-ash\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0
    assert proc.stdout == ""


def test_linha_de_credito_permitida(tmp_path):
    (tmp_path / "f.txt").write_text(
        "deriva do AuraDE (https://github.com/Cam396/aurade), de Cam396.\n"
    )
    proc = run_gate(tmp_path)
    assert proc.returncode == 0
    assert proc.stdout == ""


def test_ignore_file_pula_listados(tmp_path):
    (tmp_path / ".brand-gate-ignore").write_text("skipped.txt\n")
    (tmp_path / "skipped.txt").write_text("aurade aqui\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0


def test_ignore_file_glob(tmp_path):
    (tmp_path / ".brand-gate-ignore").write_text("gen/*.txt\n")
    gen = tmp_path / "gen"
    gen.mkdir()
    (gen / "a.txt").write_text("pacman aqui\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0


def test_ignore_file_nao_livra_outros(tmp_path):
    (tmp_path / ".brand-gate-ignore").write_text("skipped.txt\n")
    (tmp_path / "skipped.txt").write_text("aurade aqui\n")
    (tmp_path / "real.txt").write_text("aurade aqui\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 1
    assert "real.txt" in proc.stdout
    assert "skipped.txt" not in proc.stdout


def test_ignore_de_subrepo_quando_pai_varrido(tmp_path):
    repo = tmp_path / "repo-a"
    tools = repo / "tools"
    tools.mkdir(parents=True)
    (repo / ".brand-gate-ignore").write_text("tools/x.py\n")
    (tools / "x.py").write_text("archlinux aqui\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0


def test_from_preservado(tmp_path):
    (tmp_path / "c.patch").write_text("From: Cam396 <x@aurade>\n")
    proc = run_gate(tmp_path)
    assert proc.returncode == 0
