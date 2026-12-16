"""A release tag identifies one clean build for both directories."""
import pytest

from tools.build import check_release_tag


def test_release_tag_requires_one_clean_version():
    receipt = {'source_dirty': False,
               'artifacts': [{'package_version': '2026.1215.0'} for _ in range(5)]}
    tag = 'v2026.1215.0'
    check_release_tag(tag, receipt)
    for wrong in ('main', '2026.1215.0', 'v2026.1215.1'):
        with pytest.raises(ValueError, match='version'):
            check_release_tag(wrong, receipt)
    with pytest.raises(ValueError, match='clean'):
        check_release_tag(tag, dict(receipt, source_dirty=True))
    receipt['artifacts'][-1]['package_version'] = '2026.1215.1'
    with pytest.raises(ValueError, match='version'):
        check_release_tag(tag, receipt)
