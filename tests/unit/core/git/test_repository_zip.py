import io
import stat
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest
from git import Repo

from osa_tool.core.git import archive
from osa_tool.core.git.archive import unpack_repository_zip


def _zip_bytes(entries):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for path, contents in entries:
            archive.writestr(path, contents)
    return buffer.getvalue()


def test_repository_zip_preserves_project_archives(tmp_path):
    source = tmp_path / "upload.ZIP"
    data = _zip_bytes([("fixture.csv", "value\n42\n")])
    dependencies = _zip_bytes([("settings.json", "{}"), ("data.ZIP", data)])
    source.write_bytes(
        _zip_bytes(
            [
                ("project-main/.git/config", "[core]\n\tworktree = /ignored"),
                ("project-main/.gitignore", "*.csv"),
                ("project-main/README.md", "# Test"),
                ("__MACOSX/._project-main", "metadata"),
                ("project-main/resources/dependencies.zip", dependencies),
                ("project-main/resources/.git.zip", data),
                ("project-main/resources/dependencies/fixture.csv", "42"),
            ]
        )
    )

    output = tmp_path / "results"
    root = unpack_repository_zip(str(source), output, "snapshot")

    assert root == output / "upload"
    assert list(output.iterdir()) == [root]
    assert source.is_file()
    assert (root / "resources/dependencies.zip").read_bytes() == dependencies
    assert (root / "resources/dependencies/fixture.csv").read_text() == "42"
    with Repo(root) as repo:
        assert repo.active_branch.name == "snapshot"
        assert repo.git.ls_files().splitlines() == [
            ".gitignore",
            "README.md",
            "resources/.git.zip",
            "resources/dependencies.zip",
            "resources/dependencies/fixture.csv",
        ]
        assert not repo.config_reader().has_option("core", "worktree")


def test_zip_wrapping_an_archive_finds_the_project_root(tmp_path):
    source = tmp_path / "upload.zip"
    project = _zip_bytes([("project-main/README.md", "# Test")])
    source.write_bytes(_zip_bytes([("project.zip", project)]))

    assert (unpack_repository_zip(str(source), tmp_path) / "README.md").read_text() == "# Test"


@pytest.mark.parametrize(
    ("name", "contents", "message"),
    [
        ("../escaped.py", b"file", "Unsafe repository ZIP path"),
        ("/escaped.py", b"file", "Unsafe repository ZIP path"),
        ("C:\\escaped.py", b"file", "Unsafe repository ZIP path"),
        ("data.zip", b"invalid ZIP", "Cannot unpack repository ZIP data.zip"),
        (".git/config", b"[core]", "contains no project files"),
    ],
)
def test_invalid_zip_preserves_upload_and_removes_staging(tmp_path, name, contents, message):
    source = tmp_path / "upload.zip"
    original = _zip_bytes([(name, contents)])
    source.write_bytes(original)
    output = tmp_path / "results"

    with pytest.raises(ValueError, match=message):
        unpack_repository_zip(str(source), output, delete_zip=True)

    assert source.read_bytes() == original
    assert list(output.iterdir()) == []
    assert not (tmp_path / "escaped.py").exists()


def test_zip_rejects_symlink_entries(tmp_path):
    link = ZipInfo("link")
    link.create_system = 3
    link.external_attr = (stat.S_IFLNK | 0o777) << 16
    source = tmp_path / "upload.zip"
    source.write_bytes(_zip_bytes([(link, "../outside")]))

    with pytest.raises(ValueError, match="Unsupported repository ZIP entry type"):
        unpack_repository_zip(str(source), tmp_path)

    assert list(tmp_path.iterdir()) == [source]


def test_zip_preserves_existing_output_and_upload(tmp_path):
    source = tmp_path / "upload.zip"
    source.write_bytes(_zip_bytes([("README.md", "new content")]))
    target = tmp_path / "upload"
    target.mkdir()
    existing = target / "README.md"
    existing.write_text("existing content")

    with pytest.raises(FileExistsError, match="Repository output already exists"):
        unpack_repository_zip(str(source), tmp_path, delete_zip=True)

    assert source.is_file()
    assert existing.read_text() == "existing content"


def test_preserves_single_source_directory(tmp_path):
    source = tmp_path / "snapshot.zip"
    source.write_bytes(_zip_bytes([("src/main.py", "pass")]))
    root = unpack_repository_zip(str(source), tmp_path)
    assert (root / "src/main.py").is_file()


def test_cleanup_failure_keeps_installed_snapshot_usable(tmp_path, monkeypatch):
    source = tmp_path / "upload.zip"
    source.write_bytes(_zip_bytes([("README.md", "Project")]))

    unlink = Path.unlink

    def fail_upload_cleanup(path, *args, **kwargs):
        if path == source:
            raise PermissionError("locked")
        return unlink(path, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", fail_upload_cleanup)
    root = unpack_repository_zip(str(source), tmp_path, delete_zip=True)
    assert source.exists()
    assert (root / "README.md").read_text() == "Project"


def test_rejects_excess_entries_before_opening_zip(tmp_path, monkeypatch):
    source = tmp_path / "upload.zip"
    source.write_bytes(_zip_bytes([("one", "1"), ("two", "2")]))
    monkeypatch.setattr(archive, "_MAX_ENTRIES", 1)
    monkeypatch.setattr(
        archive.zipfile,
        "ZipFile",
        lambda *_: pytest.fail("directory allocated before validation"),
    )
    with pytest.raises(ValueError, match="entry limit"):
        unpack_repository_zip(str(source), tmp_path)
    assert source.exists()


def test_configured_snapshot_date_rejected_before_import(tmp_path):
    from osa_tool.run import prepare_zip_input
    from osa_tool.utils.arguments_parser import build_parser_from_yaml

    source = tmp_path / "upload.zip"
    source.write_bytes(_zip_bytes([("README.md", "Project")]))
    config = tmp_path / "osa.toml"
    config.write_text("[git]\nbased_on_date = 2025-01-01\n")
    args = build_parser_from_yaml(["settings"]).parse_args(["-r", str(source), "--config-file", str(config)])

    with pytest.raises(ValueError, match="requires Git history"):
        prepare_zip_input(args)
    assert source.is_file()


def test_wrapped_zip_shares_entry_budget(tmp_path, monkeypatch):
    source = tmp_path / "upload.zip"
    source.write_bytes(_zip_bytes([("project.zip", _zip_bytes([("one", "1"), ("two", "2")]))]))
    monkeypatch.setattr(archive, "_MAX_ENTRIES", 2)
    with pytest.raises(ValueError, match="entry limit"):
        unpack_repository_zip(str(source), tmp_path)
    assert list(tmp_path.iterdir()) == [source]


@pytest.mark.parametrize("prefix", [b"", b"Prepended data"])
def test_zip64_directory_with_archive_comment(tmp_path, monkeypatch, prefix):
    monkeypatch.setattr(archive.zipfile, "ZIP_FILECOUNT_LIMIT", 1)
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as zipped:
        zipped.comment = b"Snapshot"
        zipped.writestr("one", "1")
        zipped.writestr("two", "2")
    source = tmp_path / "upload.zip"
    source.write_bytes(prefix + buffer.getvalue())
    root = unpack_repository_zip(str(source), tmp_path)
    assert (root / "two").read_text() == "2"
