# Package releases and review

1. Make the workflow change in the shared source, with synthetic package regression coverage.
2. Run package tests and build both environments from the same commit. Check bundled references, URLs, identity and ZIP contents.
3. Run MCP compatibility and real-host acceptance checks against the intended deployment. Use disposable devices and verified cleanup. Package unit tests are not real ChatGPT E2E evidence.
4. Update the changelog. Record package version, repository commit, checksums and compatible backend revision. Tag a validated source revision when preparing a release; CI retains its package artifacts.
5. For an existing private connection, use the registered-package helper with the privately downloaded ZIP and verify the installed identity, version, skill and reference. Do not replace its mapping with a scaffold.
6. For public submission, build the portable MCP package and inspect dist/submission-preflight.json. Resolve every listing/review blocker and complete live acceptance before submitting. A successful build alone does not mean submission readiness. Current OpenAI public submission rejects `.app.json` references. Keep reviewer credentials and instructions in the secure portal, outside this repository and ZIP.
7. Deploy backward-compatible backend changes independently. Rescan/refresh tool definitions through the supported host workflow when needed. Package instruction/metadata updates use the package distribution process.

Do not edit generated ZIPs as the source of truth. Preserve installed connection identities. Public GitHub commits and tags alone do not update a ChatGPT public directory release.

For the ChatGPT update, maintain production review cases, commerce disclosure,
countries and release notes in `providers/chatgpt/publication/metadata.json`.
The production build uses the larger logo in the same directory. Check the
inherited demo URL against each release. An empty countries list selects
all available countries and clears previous restrictions on upload.
These overrides leave the private workspace package and Claude source unchanged.

Reviewer account: dedicated sample tenant, ready-to-use synthetic devices/apps and no interactive MFA/email/SMS prerequisite. Test all submitted scenarios before review. Keep real accounts, access credentials, fleet identifiers and account-specific acceptance evidence outside this repository.

References:

- https://developers.openai.com/plugins/build/plugins
- https://developers.openai.com/plugins/deploy/submission
- https://developers.openai.com/plugins/deploy/app-review

## Plugin versioning

New plugin releases use calendar-based Semantic Versioning: `YYYY.MDD.N`,
where the middle component is the integer value of zero-padded `MMDD`, with
leading zeroes removed, and N is a zero-based daily sequence. Use the UTC
publication date. For example, `2026.1025.0`, then `2026.1025.1`; January 5
is `2027.105.0`. No leading `v` or zero-padded numeric components occur in the
manifest. An optional Git tag can prefix the same version with `v`.

OpenAI requires SemVer, so the four-part date and padded suffix used by some
app packages cannot be copied literally. This scheme retains the calendar
and daily-sequence convention using three SemVer numeric components.
The package version is independent of MCP API v1 and MCP protocol versions;
a year/date change never authorizes breaking tools.

Keep portable dev/prod and registered manifest versions equal. The registered
update helper uses the reviewed source version and rejects an unchanged or
older target, rather than inventing a separate version from the downloaded
ZIP. Generate all overlays and bundles from their authoritative sources.
Old published versions remain unchanged; moving from 1.0.19 needs no account
migration or reconnection. Updating installed packages is a separate release
action.

Requirement: https://developers.openai.com/plugins/deploy/submission-errors

## Shared release tags

1. Start from a clean reviewed commit. Run `python -m pytest -q` and
   `python tools/build.py`. Verify the source SHA, all package versions and
   hashes in `dist/provenance.json`. Complete the applicable live checks above.
2. Create one annotated tag matching the shared version, for example
   `git tag -a v2026.1215.0 -m "Reefy 2026.1215.0" <reviewed-sha>`.
   Push that tag alone with `git push origin refs/tags/v2026.1215.0`.
   Wait for the tag build to pass. Check its source SHA against the commit
   the tag resolves to. Never move or reuse a tag, even after a failed build.
3. Use the tag build for the ChatGPT ZIP. If the portal inherits existing
   OAuth settings, verify and record any approved portal-only difference
   and the uploaded ZIP checksum separately. Keep the source ZIP unchanged.
4. In Claude, select `plugins/reefy` and enter that exact tag in Branch or tag.
   Verify the resolved commit, connector registration and publisher preview.
   Keep auto-publish off. Review and publish each provider separately.
   For later updates, select the new tag explicitly and repeat validation.
