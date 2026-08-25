from __future__ import annotations

from pathlib import Path
from typing import IO, Any, cast

import pytest

import hesiva.database.durability as durability


class _RecordingPath:
    def __init__(self, handle: IO[bytes]) -> None:
        self.handle = handle
        self.modes: list[str] = []

    def open(self, mode: str) -> IO[bytes]:
        self.modes.append(mode)
        return self.handle


def test_windows_file_sync_opens_completed_file_writable(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    file_handle = (tmp_path / "durable.bin").open("w+b")
    file_descriptor = file_handle.fileno()
    recording_path = _RecordingPath(file_handle)
    synced_descriptors: list[int] = []
    monkeypatch.setattr(durability.os, "name", "nt")
    monkeypatch.setattr(durability.os, "fsync", synced_descriptors.append)

    durability.sync_file(cast(Any, recording_path))

    assert recording_path.modes == ["r+b"]
    assert synced_descriptors == [file_descriptor]
    assert file_handle.closed


def test_windows_directory_sync_is_not_attempted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(durability.os, "name", "nt")
    monkeypatch.setattr(
        durability.os,
        "open",
        lambda *_args, **_kwargs: pytest.fail("Windows must not open a directory for fsync"),
    )

    durability.sync_parent_directory(cast(Any, _RecordingPath(cast(Any, None))))
