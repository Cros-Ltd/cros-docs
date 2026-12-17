"""Testes do mapa de renomeação AuraDE -> Cros (Task 2)."""

from rename import apply, rename_text


def test_dbus_name():
    assert rename_text("org.aurade.Power") == "org.cros.Power"


def test_env():
    assert rename_text("AURADE_OZONE_PLATFORM") == "CROS_OZONE_PLATFORM"


def test_longest_first():
    assert rename_text("chromiumos-ash-session.sh") == "cros-shell-session.sh"


def test_from_header_untouched():
    assert rename_text(
        "From: Cam396 <x@aurade>\n", patch=True
    ).startswith("From: Cam396 <x@aurade>")


def test_filename(tmp_path):
    (tmp_path / "aurade-powerd").write_text("")
    apply(tmp_path)
    assert (tmp_path / "cros-powerd").exists()


def test_pascal_variant():
    assert rename_text("IsAuraDeLocalUser") == "IsCrosLocalUser"


def test_camel_variant():
    assert rename_text("auraDeStatusSpace_") == "crosStatusSpace_"


def test_capitalized_variant():
    assert rename_text("mountAuradeShell") == "mountCrosShell"


def test_upper_variant():
    assert rename_text('os.path.join(AURADE, "ui")') == 'os.path.join(CROS, "ui")'
