"""Claude ZIPs use one remote server, with no registered ChatGPT connection."""
import hashlib
import json
import zipfile
import struct

import pytest

import package
from tools import build

SETUP = 'skills/reefy-setup/SKILL.md'
DEVELOP = 'skills/reefy-develop/SKILL.md'
GUIDE = 'skills/reefy-setup/references/new-device.md'
FORMAT = 'skills/reefy-develop/references/project-format.md'
MANIFEST = '.claude-plugin/plugin.json'
ICON = '.claude-plugin/icon.png'


@pytest.mark.parametrize('domain, name', [('reefy.dev', 'reefy-dev'), ('reefy.ai', 'reefy')])
def test_claude_package(domain, name):
    files = package.render_claude_package(domain)
    existing = package.render_package(domain)
    assert set(files) == {MANIFEST, ICON, '.mcp.json', SETUP, DEVELOP, GUIDE, FORMAT, 'README.md', 'LICENSE'}
    icon = files[ICON]
    assert icon.startswith(b'\x89PNG\r\n\x1a\n') and icon[12:16] == b'IHDR'
    assert struct.unpack('>II', icon[16:24]) == (512, 512)
    assert len(icon) < 2_000_000
    assert ICON not in existing and ICON not in package.render_workspace_package()
    listing = files['README.md'].decode()
    assert len(listing.split()) >= 40
    assert f'https://{domain}/about' in listing and 'Connected apps' in listing
    manifest = json.loads(files[MANIFEST])
    assert manifest['name'] == name
    assert manifest['version'] == json.loads(existing['plugin.json'])['version']
    assert manifest['author']['name'] == 'Reefy'
    assert manifest['homepage'] == 'https://' + domain
    assert manifest['description']
    assert json.loads(files['.mcp.json']) == {
        'mcpServers': {name: {'type': 'http', 'url': f'https://{domain}/mcp'}}
    }
    assert files[FORMAT] == existing[FORMAT]
    assert files[GUIDE] == existing[GUIDE]
    for path, data in files.items():
        if path == ICON:
            continue
        assert b'{{' not in data
        if path != GUIDE:
            assert b'ChatGPT' not in data and b'OpenAI' not in data
    for key in (SETUP, DEVELOP):
        assert files[key].startswith(f'---\nname: {key.split("/")[1]}\ndescription: '.encode())
    setup = files[SETUP].decode()
    for phrase in ('get_app_catalog', 'get_device_storage', 'preserve_internal_storage:true',
                   'confirm_erase:true', 'confirm_reboot:true', 'get_firmware_update',
                   'device_reported', 'get_operation', 'app_url', 'Continue setup',
                   'no more than seven reads', 'Never assume background notifications'):
        assert phrase in setup
    assert 'native event-triggered task' not in setup
    develop = files[DEVELOP].decode()
    for phrase in ('apply_private_app_project_changes', 'source_conflict', 'get_private_app_project_logs',
                   'install_private_app', 'update_private_app', 'existing /data layout', 'get_operation'):
        assert phrase in develop
    assert 'get_private_app_project_connection' not in develop


@pytest.mark.parametrize('domain', ['reefy.dev.example', 'localhost', 'https://reefy.ai', ''])
def test_unknown_deployment_rejected(domain):
    with pytest.raises(ValueError):
        package.render_claude_package(domain)


def test_archives_and_receipts(tmp_path, monkeypatch):
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build.subprocess, 'check_output', lambda args, **kw: 'a'*40 if 'HEAD' in args else '')
    receipt = build.build()
    assert receipt['source_dirty'] is False
    artifacts = {a['file']: a for a in receipt['artifacts']}
    assert set(artifacts) == {'reefy.zip', 'reefy-dev.zip', 'reefy-dev-workspace.zip',
                              'reefy-claude.zip', 'reefy-dev-claude.zip'}
    destination = tmp_path / 'dist'
    license_text = (package.REPOSITORY / 'LICENSE').read_bytes()
    assert license_text.startswith(b'MIT License\n\nCopyright (c) 2026 Reefy\n')
    for name, entry in artifacts.items():
        path = destination / name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert entry['sha256'] == digest
        assert f'{digest}  {name}\n' in (destination / 'SHA256SUMS').read_text()
        with zipfile.ZipFile(path) as archive:
            assert archive.read('LICENSE') == license_text
        if not name.endswith('-claude.zip'):
            continue
        assert entry['artifact_kind'] == 'claude-plugin'
        with zipfile.ZipFile(path) as archive:
            assert {n: archive.read(n) for n in archive.namelist()} == package.render_claude_package(entry['domain'])
            assert json.loads(archive.read(MANIFEST))['version'] == entry['package_version']
    assert receipt == build.build()
    preflight = json.loads((destination / 'submission-preflight.json').read_text())
    assert {p['file'] for p in preflight['packages']} == {'reefy.zip', 'reefy-dev.zip'}


def test_shared_project_readiness_and_missing_commit_recovery():
    packages = [package.render_workspace_package()]
    for domain in ('reefy.dev', 'reefy.ai'):
        packages.extend((package.render_package(domain), package.render_claude_package(domain)))
    for files in packages:
        skill = files[DEVELOP].decode()
        assert skill.index('ensure_development_service') < skill.index('prepare_private_app_project')
        for expected in ('confirmation_required', 'interrupt_builds=true', 'explicit approval',
                         'Only proceed on `ready`', 'If the commit is missing', 'verify the intended changes',
                         'Never guess a commit', 'Never repeat an edit just to discover its commit'):
            assert expected in skill


@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_claude_spoken_status_and_resume(domain):
    files = package.render_claude_package(domain)
    for path in (SETUP, DEVELOP):
        skill = files[path].decode()
        assert 'each pending check' in skill
        assert 'Continue setup' in skill
        assert 'never dictate' in skill.lower() or 'never read a URL' in skill
    assert 'failed build' in files[DEVELOP].decode()


@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_claude_verified_owner_link_without_widget(domain):
    files = package.render_claude_package(domain)
    for path in (SETUP, DEVELOP):
        skill = files[path].decode()
        assert 'one **Open app** Markdown link' in skill
        assert 'get_operation.app_url' in skill
        assert 'Do not call `render_app_launcher` again' in skill
        assert 'Never assume a card appeared' in skill
        assert 'Never construct a URL' in skill
        assert 'if no launcher is visible' not in skill
        assert 'Use a visible launcher if available' not in skill


@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_preservation_is_an_explicit_json_boolean(domain):
    for render in (package.render_claude_package, package.render_package):
        files = render(domain)
        for path in (SETUP, GUIDE):
            text = files[path].decode()
            assert '{"preserve_internal_storage": true}' in text
            assert 'Never quote the boolean' in text
            assert '{"preserve_internal_storage": "true"}' not in text
            assert 'get_device_storage' in text or 'inspect storage' in text


def test_claude_voice_uses_advertised_wait_only():
    for domain in ('reefy.dev', 'reefy.ai'):
        files = package.render_claude_package(domain)
        for path in (SETUP, DEVELOP):
            text = files[path].decode()
            assert 'wait_seconds' in text and '15' in text and 'immediate' in text
            assert 'seven reads' in text and '90 seconds' in text
        assert 'JSON null' in files[DEVELOP].decode()
        assert 'action' in files[DEVELOP].decode()
        assert b'wait_seconds' not in package.render_package(domain)[SETUP]


def test_github_claude_bundle_matches_production_package():
    """A checkout must expose the same skills and remote server as the reviewed ZIP."""
    directory = package.REPOSITORY / 'plugins/reefy'
    files = {p.relative_to(directory).as_posix(): p.read_bytes()
             for p in directory.rglob('*') if p.is_file()}
    assert files == package.render_claude_package('reefy.ai'), (
        'Regenerate the Claude bundle with python tools/sync_workspace.py'
    )
    assert not any(p.is_symlink() for p in directory.rglob('*'))
    assert not any(b'https://reefy.dev/' in v for v in files.values())
