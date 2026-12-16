"""Repository automation for reproducible plugin artifacts."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from package import DEPLOYMENTS, render_claude_package, render_package, render_workspace_package
from tools.submission_checks import listing_issues, review_issues


def write_archive(path, files):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)


def check_release_tag(tag, receipt):
    if receipt['source_dirty']:
        raise ValueError('Release tags require a clean checkout')
    versions = {a['package_version'] for a in receipt['artifacts']}
    if len(versions) != 1 or tag != 'v' + next(iter(versions)):
        raise ValueError('Release tag must match every package version')


def build():
    destination = ROOT / 'dist'
    destination.mkdir(exist_ok=True)
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip())
    artifacts = []
    preflight = []

    def archive(filename, domain, kind, files, manifest='plugin.json'):
        path = destination / filename
        write_archive(path, files)
        artifacts.append({'file': filename, 'domain': domain,
                          'package_version': json.loads(files[manifest])['version'],
                          'artifact_kind': kind,
                          'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})

    for domain, name in DEPLOYMENTS.items():
        files = render_package(domain)
        archive(name + '.zip', domain, 'portable-scaffold', files)
        preflight.append({'file': name + '.zip', 'listing_issues': listing_issues(files, public=domain == 'reefy.ai'),
                          'review_issues': review_issues(files)})
    archive('reefy-dev-workspace.zip', 'reefy.dev', 'registered-workspace-package',
            render_workspace_package())
    for domain, name in DEPLOYMENTS.items():
        archive(name + '-claude.zip', domain, 'claude-plugin', render_claude_package(domain),
                '.claude-plugin/plugin.json')
    receipt = {'source_sha': source, 'source_dirty': dirty,
               'artifact_kind': 'package-build', 'artifacts': artifacts}
    (destination / 'submission-preflight.json').write_text(json.dumps({'source_sha': source, 'packages': preflight, 'note': 'Offline checks only; live acceptance, reviewer access and portal approval are separate.'}, indent=2) + '\n')
    (destination / 'provenance.json').write_text(json.dumps(receipt, indent=2) + '\n')
    (destination / 'SHA256SUMS').write_text(''.join(a['sha256'] + '  ' + a['file'] + '\n' for a in artifacts))
    return receipt


if __name__ == '__main__':
    result = build()
    if os.environ.get('GITHUB_REF_TYPE') == 'tag':
        check_release_tag(os.environ['GITHUB_REF_NAME'], result)
    print(json.dumps(result, indent=2))
