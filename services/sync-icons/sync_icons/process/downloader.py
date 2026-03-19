import logging
import subprocess
import zipfile
from typing import TYPE_CHECKING

import httpx


if TYPE_CHECKING:
    from pathlib import Path


logger = logging.getLogger("sync_icons")


_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; diagram-mcp-sync/1.0)",
}


def download_zip(url: str, dest_dir: Path) -> Path:
    """
    Download a ZIP from *url*, extract into *dest_dir*, return extraction root.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    zip_path = dest_dir / "archive.zip"
    logger.debug("Downloading ZIP: %s", url)

    with (
        httpx.Client(follow_redirects=True, timeout=120, headers=_HEADERS) as client,
        client.stream("GET", url) as resp,
    ):
        resp.raise_for_status()
        with zip_path.open("wb") as f:
            for chunk in resp.iter_bytes(chunk_size=8192):
                f.write(chunk)

    logger.debug("Extracting ZIP to %s", dest_dir)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(dest_dir)

    zip_path.unlink()
    return dest_dir


def clone_repo(repo_url: str, dest_dir: Path, *, sparse_paths: list[str] | None = None) -> Path:
    """
    Shallow-clone *repo_url* into *dest_dir*.
    """
    if sparse_paths:
        return _sparse_clone(repo_url, dest_dir, sparse_paths)

    logger.debug("Shallow-cloning %s", repo_url)
    subprocess.run(
        ["git", "clone", "--depth=1", "--single-branch", repo_url, str(dest_dir)],
        check=True,
        capture_output=True,
    )
    return dest_dir


def _sparse_clone(repo_url: str, dest_dir: Path, sparse_paths: list[str]) -> Path:
    """
    Sparse-checkout clone: initialise repo then fetch only specified paths.
    """
    logger.debug("Sparse-cloning %s (paths: %s)", repo_url, sparse_paths)
    subprocess.run(
        ["git", "clone", "--depth=1", "--filter=blob:none", "--sparse", repo_url, str(dest_dir)],
        check=True,
        capture_output=True,
    )

    subprocess.run(
        ["git", "sparse-checkout", "set", "--no-cone", *sparse_paths],
        check=True,
        capture_output=True,
        cwd=dest_dir,
    )
    return dest_dir
