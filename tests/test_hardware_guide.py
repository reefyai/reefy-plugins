"""Keep boot and hardware guidance consistent across provider packages."""
import pytest
import package


@pytest.mark.parametrize('render', [package.render_package, package.render_claude_package])
@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_first_boot_and_hardware_visuals(render, domain):
    files = render(domain)
    guide = files['skills/reefy-setup/references/new-device.md'].decode()
    skill = files['skills/reefy-setup/SKILL.md'].decode()
    boot = guide.split('## Boot and continue in chat')[1].split('Once the user is ready')[0]
    normal, troubleshooting = boot.split('Only if the computer starts another operating system')
    assert 'GMKtec' in normal and 'automatically' in normal
    assert 'leave it plugged in' in normal
    assert not any(term in normal.lower() for term in ('bios', 'boot menu', 'keyboard', 'uefi'))
    assert 'one-time boot menu' in troubleshooting and 'security protections' in troubleshooting
    assert 'GMKtec' in skill and 'power on' in skill and 'Never search' in skill
    assert 'verified exact-product photos' not in skill
    for name in ('nano-usb', 'g5s-usb'):
        assert guide.count(f'https://{domain}/static/reefy-setup/{name}.png') == 1
    assert 'setup illustration' in guide and 'K13' in guide
    assert 'Never search' in guide and 'plain links' in guide
    assert 'show a verified product photo' not in guide
    if render is package.render_package and domain == 'reefy.dev':
        assert package.render_workspace_package()['skills/reefy-setup/references/new-device.md'].decode() == guide


@pytest.mark.parametrize('render', [package.render_package, package.render_claude_package])
@pytest.mark.parametrize('domain', ['reefy.dev', 'reefy.ai'])
def test_checkout_is_always_external_even_with_permission(render, domain):
    files = render(domain)
    setup = files['skills/reefy-setup/SKILL.md'].decode()
    description, instructions = setup.split('---\n')[1:3]
    guide = files['skills/reefy-setup/references/new-device.md'].decode()
    for text in (description, instructions, guide):
        assert 'retailer handles ordering and payment' in text
        assert 'no tools' in text.lower()
        assert 'do not purchase anything without' not in text
    assert 'even with explicit permission' in instructions
    assert 'suggest one suitable pair' in guide
