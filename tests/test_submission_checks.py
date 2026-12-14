"""Synthetic listing preflight catches package blockers before portal upload."""
import json
import pytest
from package import render_package
from tools.submission_checks import listing_issues


@pytest.fixture
def candidate():
    files = render_package('reefy.ai')
    manifest = json.loads(files['plugin.json'])
    manifest['extensions']['com.openai']['interface'] = {
        'displayName': 'Synthetic app', 'shortDescription': 'Manage synthetic devices',
        'longDescription': 'Manage devices in a synthetic account.',
        'developerName': 'Synthetic publisher', 'category': 'Developer Tools',
        'websiteURL': 'https://synthetic.example',
        'supportURL': 'https://synthetic.example/support',
        'privacyPolicyURL': 'https://synthetic.example/privacy',
        'termsOfServiceURL': 'https://synthetic.example/terms',
        'logo': './assets/reefy.png', 'composerIcon': './assets/reefy.png',
        'defaultPrompt': ['Show my devices'],
    }
    files['plugin.json'] = json.dumps(manifest).encode()
    return files


def test_complete_listing_and_bundled_icon_pass(candidate):
    assert listing_issues(candidate) == []


@pytest.mark.parametrize('field,value', [
    ('shortDescription', 'x' * 31), ('longDescription', ''),
    ('termsOfServiceURL', None), ('supportURL', 'http://synthetic.example'),
    ('privacyPolicyURL', 'https://secret@synthetic.example'),
    ('logo', '../outside.png'), ('composerIcon', './assets/missing.png'),
    ('defaultPrompt', ['a', 'b', 'c', 'd']),
])
def test_invalid_listing_is_reported_without_changing_package(candidate, field, value):
    manifest = json.loads(candidate['plugin.json'])
    manifest['extensions']['com.openai']['interface'][field] = value
    candidate['plugin.json'] = json.dumps(manifest).encode()
    before = dict(candidate)
    assert any(field in issue for issue in listing_issues(candidate))
    assert candidate == before


@pytest.mark.parametrize('path', ['.app.json', 'hooks/start.json'])
def test_registered_connections_and_lifecycle_hooks_are_not_submission_packages(candidate, path):
    candidate[path] = b'{}'
    assert any('Public submission' in issue for issue in listing_issues(candidate))


def test_approved_production_listing_and_terms_have_no_offline_listing_blockers():
    files = render_package('reefy.ai')
    interface = json.loads(files['plugin.json'])['extensions']['com.openai']['interface']
    assert interface['displayName'] == 'Reefy'
    assert interface['shortDescription'] == 'Manage your AI computers'
    assert 'Use text or ChatGPT Voice' in interface['longDescription']
    assert 'GPU-powered computers' in interface['longDescription']
    assert interface['termsOfServiceURL'] == 'https://reefy.ai/terms'
    assert listing_issues(files) == []


def test_review_materials_are_not_silently_claimed_complete(candidate):
    from tools.submission_checks import review_issues
    manifest = json.loads(candidate['plugin.json'])
    manifest['extensions']['com.openai'].pop('review', None)
    manifest['extensions']['com.openai'].pop('publication', None)
    candidate['plugin.json'] = json.dumps(manifest).encode()
    issues = review_issues(candidate)
    assert len(issues) == 4
    settings = manifest['extensions']['com.openai']
    positive = {'description':'Synthetic case','prompt':'Show a synthetic record','tools_triggered':'read_synthetic','expected_behavior':'Show only owned synthetic data'}
    negative = {'description':'Synthetic denial','prompt':'Read another account'}
    settings['review'] = {'test_cases': {'positive':[positive] * 5, 'negative':[negative] * 3}, 'demo_recording_url':'https://synthetic.example/demo'}
    settings['publication'] = {'release_notes':'Synthetic release notes'}
    candidate['plugin.json'] = json.dumps(manifest).encode()
    assert review_issues(candidate) == []
    settings['review']['test_credentials'] = 'synthetic-only'
    candidate['plugin.json'] = json.dumps(manifest).encode()
    assert any('secure portal' in i for i in review_issues(candidate))


def test_build_retains_submission_blockers_for_the_exact_archives(monkeypatch, tmp_path):
    import zipfile
    from tools import build
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build.subprocess, 'check_output', lambda args, **kwargs: 'a' * 40 if args[1] == 'rev-parse' else '')
    build.build()
    report = json.loads((tmp_path / 'dist/submission-preflight.json').read_text())
    assert report['source_sha'] == 'a' * 40
    assert {p['file'] for p in report['packages']} == {'reefy.zip', 'reefy-dev.zip'}
    for package in report['packages']:
        with zipfile.ZipFile(tmp_path / 'dist' / package['file']) as archive:
            files = {name: archive.read(name) for name in archive.namelist()}
        assert package['listing_issues'] == listing_issues(files, public=package['file'] == 'reefy.zip')
        from tools.submission_checks import review_issues
        assert package['review_issues'] == review_issues(files)


def test_public_review_materials_are_complete_without_account_credentials():
    from tools.submission_checks import review_issues
    for domain in ('reefy.dev', 'reefy.ai'):
        files = render_package(domain)
        settings = json.loads(files['plugin.json'])['extensions']['com.openai']
        assert review_issues(files) == []
        assert len(settings['review']['test_cases']['positive']) == 5
        assert len(settings['review']['test_cases']['negative']) == 3
        assert 'test_credentials' not in settings['review']
        assert 'reviewer_instructions' not in settings['review']
        assert settings['review']['demo_recording_url'].startswith('https://youtu.be/')


def test_production_update_preserves_private_settings_and_demo():
    def settings(domain):
        return json.loads(render_package(domain)['plugin.json'])['extensions']['com.openai']

    public = settings('reefy.ai')
    dev = settings('reefy.dev')
    assert public['publication']['countries'] == []
    assert 'Initial public release' not in public['publication']['release_notes']
    assert 'countries' not in dev['publication']
    review = public['review']
    assert review['commerce'] is False
    assert 'retailers' in review['commerce_description'].lower()
    assert 'commerce' not in dev['review']
    assert review['demo_recording_url'] == dev['review']['demo_recording_url']
    create, update = review['test_cases']['positive'][-2:]
    assert 'ensure_development_service' in create['tools_triggered']
    assert 'update_private_app' in update['tools_triggered']
    assert all('no Reefy tools' in case['description'] for case in review['test_cases']['negative'])


def test_public_logo_requires_more_pixels_than_composer_icon(candidate):
    import struct
    icon = candidate['assets/reefy.png']
    candidate['assets/reefy.png'] = icon[:16] + struct.pack('>II', 64, 64) + icon[24:]
    assert [issue.split(':')[0] for issue in listing_issues(candidate)] == ['logo']
