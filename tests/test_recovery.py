"""Both providers must recover an interrupted setup from the same instructions."""
import pytest

import package


@pytest.mark.parametrize('render', [package.render_package, package.render_claude_package])
@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_continue_after_voice(render, domain):
    skill = render(domain)['skills/reefy-setup/SKILL.md'].decode()
    recovery = next((p for p in skill.split('\n\n') if 'find_setup_operation' in p), '')
    for term in ('Continue setup', 'Voice', 'request_id', 'device_uuid', 'adopt', 'install',
                 'get_operation', '24 hours', 'ambiguous', 'Never repeat'):
        assert term in recovery
    if render is package.render_package and domain == 'reefy.dev':
        assert recovery in package.render_workspace_package()['skills/reefy-setup/SKILL.md'].decode()

@pytest.mark.parametrize('render', [package.render_package, package.render_claude_package])
@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_voice_handoff_does_not_revive_another_chat(render, domain):
    skill = render(domain)['skills/reefy-setup/SKILL.md'].decode()
    trigger, body = skill.split('---', 2)[1:]
    assert 'Continue setup' in trigger
    resume = next(p for p in body.split('\n\n') if 'find_setup_operation' in p)
    for term in ('current conversation', 'connected account', 'other chats', 'saved memories',
                 'even if', 'new text turn', 'list_devices', 'never substitute',
                 'get_operation', 'missing', 'ambiguous', 'Never repeat'):
        assert term in resume
    assert resume.index('current conversation') < resume.index('list_devices')
    assert 'Guppy' not in resume
    assert 'Setup is in progress.' in body
    assert 'Startup requested. Waiting for device confirmation.' in body
    assert 'The app is starting.' not in body
    assert 'announce when adoption and installation start' not in body
    assert 'each pending check' in body
    assert 'Never say "has started up"' in body
    assert 'the same installation' in body
    assert '`completed`' in body and '`device_reported`' in body
    assert 'only after' in body
    if render is package.render_package and domain == 'reefy.dev':
        assert resume in package.render_workspace_package()['skills/reefy-setup/SKILL.md'].decode()


@pytest.mark.parametrize('files', [
    package.render_workspace_package(),
    package.render_package('reefy.dev'),
    package.render_package('reefy.ai'),
])
def test_chatgpt_resumes_single_voice_intent(files):
    skill = files['skills/reefy-setup/SKILL.md'].decode()
    trigger, body = skill.split('---', 2)[1:]
    assert 'Continue setup' in trigger.split('description:')[1][:100]
    resume = next(p for p in body.split('\n\n') if 'find_setup_operation' in p)
    for term in ('last explicit setup request', 'Device adoption', 'App startup',
                 'do not ask which', 'missing ID', 'not a new request'):
        assert term in resume
    assert resume.index('last explicit setup request') < resume.index('get_operation')

@pytest.mark.parametrize('files', [
    package.render_workspace_package(),
    *[render(domain) for render in (package.render_package, package.render_claude_package)
      for domain in ('reefy.dev', 'reefy.ai')],
])
def test_voice_progress_before_loading_and_after_handoff(files):
    setup = files['skills/reefy-setup/SKILL.md'].decode()
    description = setup.split('description: ', 1)[1].splitlines()[0]
    assert 'this chat' in description[:100]
    assert 'before naming' in description
    assert 'progress messages' in description
    assert 'post-call summary' in setup and 'startup has begun' in setup
    assert 'The app is starting.' not in setup
    develop = files['skills/reefy-develop/SKILL.md'].decode()
    assert 'The app is running.' in develop
    assert 'after verification' in develop
    assert 'one increment per page visit' in develop
    assert 'health checks' in develop


@pytest.mark.parametrize('render', [package.render_package, package.render_claude_package])
@pytest.mark.parametrize('domain', ['reefy.ai', 'reefy.dev'])
def test_private_voice_preservation_requires_verified_facts(render, domain):
    develop = render(domain)['skills/reefy-develop/SKILL.md'].decode()
    assert 'The updated app is running.' in develop
    assert 'The new build failed.' in develop
    assert 'The previous release is still running.' in develop
    assert 'This test did not change your saved data.' in develop
    assert 'only if' in develop.split('This test did not change your saved data.', 1)[1][:100]
    assert 'same data mount' in develop
