"""Prepare uploaded repository snapshots as local Git working copies."""

import ntpath
import os
import shutil
import stat
import struct
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath
from tempfile import TemporaryDirectory
from typing import BinaryIO

from git import Actor, Repo

from osa_tool.utils.logger import logger
from osa_tool.utils.utils import is_path

_MAX_DIRECTORY_BYTES = 32 * 1024**2
# Central directory file header: signature and lengths of name, extra field and comment.
_DIRECTORY_HEADER = struct.Struct("<4s24xHHH12x")
_MAX_DEPTH = 16
_MAX_PATH_PARTS = 100
_MAX_ENTRIES = 100_000
_MAX_BYTES = 2 * 1024**3


def is_repository_zip(repository: str | None) -> bool:
    if not is_path(repository):
        return False
    path = Path(repository).expanduser()
    return path.suffix.lower() == ".zip" and not path.is_dir()


def unpack_repository_zip(
    archive: str,
    output_dir: str | Path,
    branch: str | None = None,
    *,
    delete_zip: bool = False,
) -> Path:
    """Install a validated snapshot and optionally delete the source ZIP."""
    source = Path(os.path.abspath(Path(archive).expanduser()))
    source_stat = source.lstat()
    if not stat.S_ISREG(source_stat.st_mode):
        raise ValueError(f"Repository ZIP must be a regular file: {source}")
    if source_stat.st_size > _MAX_BYTES:
        raise ValueError(f"Repository ZIP exceeds the {_MAX_BYTES // 1024**3} GiB limit: {source.name}")

    output = Path(output_dir).expanduser().resolve()
    target = output / source.stem
    if target.name.casefold() == ".git":
        raise ValueError("Repository ZIP must have a name other than .git.zip")
    _require_unused_target(target)
    output.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix=".osa-zip-", dir=output) as temporary_dir:
        root = _unpack_snapshot(source, Path(temporary_dir), branch)
        if not any(path.is_file() for path in root.rglob("*")):
            raise ValueError(f"Repository ZIP contains no project files: {source.name}")
        _init_snapshot(root, branch)
        _require_unused_target(target)
        # Both paths are on the same filesystem. A concurrent OSA import can
        # only have installed a nonempty directory, which rename cannot replace.
        root.rename(target)

    if not delete_zip:
        return target

    try:
        current_stat = source.lstat()
        if not os.path.samestat(source_stat, current_stat) or current_stat.st_mtime_ns != source_stat.st_mtime_ns:
            raise OSError("The uploaded file changed during extraction")
        source.unlink()
    except FileNotFoundError:
        pass
    except OSError as exc:
        logger.warning(
            "Repository installed at %s. Could not remove upload %s: %s",
            target,
            source,
            exc,
        )
    return target


def _require_unused_target(target: Path) -> None:
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Repository output already exists: {target}. Choose a different --output directory.")


def _check_directory(stream: BinaryIO, remaining_entries: int) -> int:
    """Bound ZIP metadata before ZipFile allocates its directory and ZipInfo objects."""
    # Use the same end record as ZipFile, including ZIP64 and prepended data.
    end = zipfile._EndRecData(stream)
    if not end:
        raise zipfile.BadZipFile("Missing central directory")
    size = end[zipfile._ECD_SIZE]
    if size > _MAX_DIRECTORY_BYTES or end[zipfile._ECD_ENTRIES_TOTAL] > remaining_entries:
        raise ValueError("Repository ZIP exceeds the directory size or entry limit")
    directory_end = end[zipfile._ECD_LOCATION]
    if end[zipfile._ECD_SIGNATURE] == zipfile.stringEndArchive64:
        # _ECD_LOCATION can refer to either end record, depending on Python's
        # version. The parser leaves the stream just past the fixed ZIP64 record.
        directory_end = stream.tell() - zipfile.sizeEndCentDir64
    offset = directory_end - size
    if offset < 0:
        raise zipfile.BadZipFile("Invalid central directory offset")
    stream.seek(offset)
    count = 0
    while size:
        header = stream.read(_DIRECTORY_HEADER.size)
        if len(header) != _DIRECTORY_HEADER.size:
            raise zipfile.BadZipFile("Truncated central directory")
        signature, name, extra, comment = _DIRECTORY_HEADER.unpack(header)
        record_size = len(header) + name + extra + comment
        if signature != b"PK\x01\x02" or record_size > size:
            raise zipfile.BadZipFile("Invalid central directory entry")
        count += 1
        if count > remaining_entries:
            raise ValueError("Repository ZIP exceeds the entry limit")
        stream.seek(record_size - len(header), os.SEEK_CUR)
        size -= record_size
    return count


def _unpack_snapshot(source: Path, staging: Path, branch: str | None) -> Path:
    remaining_entries = _MAX_ENTRIES
    remaining_bytes = _MAX_BYTES
    archive = source
    for depth in range(_MAX_DEPTH + 1):
        destination = staging / str(depth)
        destination.mkdir()
        try:
            with archive.open("rb") as stream:
                remaining_entries -= _check_directory(stream, remaining_entries)
                with zipfile.ZipFile(stream) as zipped:
                    entries = zipped.infolist()
                    remaining_bytes -= sum(entry.file_size for entry in entries)
                    if remaining_bytes < 0:
                        raise ValueError("Repository ZIP exceeds the expanded size limit")
                    for entry in entries:
                        _extract_entry(zipped, entry, destination)
        except (zipfile.BadZipFile, RuntimeError) as exc:
            raise ValueError(f"Cannot unpack repository ZIP {archive.name}: {exc}") from exc

        children = list(destination.iterdir())
        if len(children) != 1:
            return destination
        child = children[0]
        if child.is_file() and child.suffix.lower() == ".zip":
            archive = child
            continue
        if child.is_dir():
            # Recognize named snapshot wrappers without discarding a lone src/ or docs/ tree.
            suffixes = tuple(f"-{name}" for name in ("main", "master", branch) if name)
            if child.name == archive.stem or child.name.endswith(suffixes):
                return child
        return destination
    raise ValueError(f"Repository ZIP exceeds {_MAX_DEPTH} levels of nested archives")


def _extract_entry(zipped: zipfile.ZipFile, entry: zipfile.ZipInfo, destination: Path) -> None:
    name = entry.orig_filename
    parts = PurePosixPath(name).parts
    if (
        name.startswith("/")
        or any(character in name for character in ("\\", "\0", ":"))
        or ".." in parts
        or len(parts) > _MAX_PATH_PARTS
        or (os.name == "nt" and any(part.endswith((".", " ")) or _is_windows_reserved(part) for part in parts))
    ):
        raise ValueError(f"Unsafe repository ZIP path: {name!r}")
    if (
        not parts
        or parts[0] == "__MACOSX"
        or parts[-1] == ".DS_Store"
        or any(part.casefold() == ".git" for part in parts)
    ):
        return

    mode = entry.external_attr >> 16 if entry.create_system == 3 else 0
    expected_type = stat.S_IFDIR if entry.is_dir() else stat.S_IFREG
    if stat.S_IFMT(mode) not in (0, expected_type):
        raise ValueError(f"Unsupported repository ZIP entry type: {name!r}")

    path = destination.joinpath(*parts)
    if entry.is_dir():
        path.mkdir(parents=True, exist_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipped.open(entry) as contents, path.open("xb") as output:
        shutil.copyfileobj(contents, output)
    if mode & 0o111:
        path.chmod(path.stat().st_mode | (mode & 0o111))


def _is_windows_reserved(name: str) -> bool:
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(name)
    return PureWindowsPath(name).is_reserved()


def _init_snapshot(root: Path, branch: str | None) -> None:
    if (root / ".git").exists():
        raise ValueError("Repository ZIP contains a path that conflicts with Git metadata")
    actor = Actor("OSA", "osa@localhost")
    env = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    # The fixed empty template prevents local templates from adding hooks.
    with Repo.init(
        root,
        initial_branch=branch or "main",
        template="",
        allow_unsafe_options=True,
        expand_vars=False,
        env=env,
    ) as repo:
        repo.git.add("--force", "--all", "--", ".", env=env)
        repo.index.commit("Import repository snapshot", author=actor, committer=actor, skip_hooks=True)
