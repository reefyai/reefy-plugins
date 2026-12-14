"""Claude ZIPs use one remote server, with no registered ChatGPT connection."""
import hashlib
import json
import zipfile

import pytest

import package
from tools import build

SETUP = 'skills/reefy-setup/SKILL.md'
DEVELOP = 'skills/reefy-develop/SKILL.md'
GUIDE = 'skills/reefy-setup/references/new-device.md'
FORMAT = 'skills/reefy-develop/references/project-format.md'
MANIFEST = '.claude-plugin/plugin.json'


@pytest.mark.parametrize('domain, name', [('reefy.dev', 'reefy-dev'), ('reefy.ai', 'reefy')])
def test_claude_package(domain, name):
    files = package.render_claude_package(domain)
    existing = package.render_package(domain)
    assert set(files) == {MANIFEST, '.mcp.json', SETUP, DEVELOP, GUIDE, FORMAT}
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
    for name, entry in artifacts.items():
        path = destination / name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert entry['sha256'] == digest
        assert f'{digest}  {name}\n' in (destination / 'SHA256SUMS').read_text()
        if not name.endswith('-claude.zip'):
            continue
        assert entry['artifact_kind'] == 'claude-plugin'
        with zipfile.ZipFile(path) as archive:
            assert {n: archive.read(n) for n in archive.namelist()} == package.render_claude_package(entry['domain'])
            assert json.loads(archive.read(MANIFEST))['version'] == entry['package_version']
    assert receipt == build.build()
    preflight = json.loads((destination / 'submission-preflight.json').read_text())
    assert {p['file'] for p in preflight['packages']} == {'reefy.zip', 'reefy-dev.zip'}
