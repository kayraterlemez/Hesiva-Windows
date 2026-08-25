import os
import subprocess
import sys
from pathlib import Path

import pytest

from hesiva.database.paths import (
    CONFIG_FILENAME,
    DATABASE_FILENAME,
    ensure_application_data_directory,
    get_application_data_directory,
    get_config_path,
    get_production_database_path,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_windows_data_directory_uses_local_app_data(tmp_path: Path) -> None:
    local_app_data = tmp_path / "LocalAppData"

    data_directory = get_application_data_directory(
        platform_name="win32",
        environment={"LOCALAPPDATA": str(local_app_data)},
        home_directory=tmp_path / "home",
    )

    assert data_directory == local_app_data / "Hesiva"
    assert not local_app_data.exists()


def test_windows_data_directory_uses_local_app_data_fallback(tmp_path: Path) -> None:
    home_directory = tmp_path / "UserProfile"

    data_directory = get_application_data_directory(
        platform_name="win32",
        environment={},
        home_directory=home_directory,
    )

    assert data_directory == home_directory / "AppData" / "Local" / "Hesiva"
    assert not home_directory.exists()


def test_non_windows_platform_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported platform for Hesiva Windows"):
        get_application_data_directory(platform_name="linux", environment={})


def test_database_path_and_directory_creation_are_explicit(
    tmp_path: Path,
) -> None:
    data_directory = tmp_path / "application-data"
    database_path = get_production_database_path(data_directory)
    config_path = get_config_path(data_directory)

    assert DATABASE_FILENAME == "hesiva.db"
    assert database_path == data_directory / DATABASE_FILENAME
    assert CONFIG_FILENAME == "config.json"
    assert config_path == data_directory / CONFIG_FILENAME
    assert not data_directory.exists()
    assert ensure_application_data_directory(data_directory) == data_directory
    assert data_directory.is_dir()


def test_importing_database_modules_has_no_data_directory_side_effect(tmp_path: Path) -> None:
    local_app_data = tmp_path / "LocalAppData"
    environment = os.environ.copy()
    environment["LOCALAPPDATA"] = str(local_app_data)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONPATH"] = str(PROJECT_ROOT / "src")

    subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import hesiva.database.base; "
                "import hesiva.database.engine; "
                "import hesiva.database.paths; "
                "import hesiva.database.session"
            ),
        ],
        cwd=tmp_path,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )

    assert not local_app_data.exists()
    assert not (tmp_path / DATABASE_FILENAME).exists()
