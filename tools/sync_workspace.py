"""Regenerate the checked-in provider bundles from authoritative sources."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from package import render_claude_package, render_workspace_package


def sync_bundle(destination, files):
    existing = {path.relative_to(destination).as_posix(): path
                for path in destination.rglob('*') if path.is_file()}
    for name, path in existing.items():
        if name not in files:
            path.unlink()
    for name, content in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def sync_workspace():
    sync_bundle(ROOT / 'plugins/reefy-dev', render_workspace_package())
    sync_bundle(ROOT / 'plugins/reefy', render_claude_package('reefy.ai'))


if __name__ == '__main__':
    sync_workspace()
