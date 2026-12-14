# Reefy for Claude

The plugin bundles `reefy-setup` and `reefy-develop` with one remote HTTP
connector. You can ask Claude to set up a computer, check hardware, install a
catalog app, or build and update a private app. The same workflows and consent
rules power the ChatGPT packages.

## Install a test build

Use a deployment that accepts Claude's OAuth callbacks. Start with dev.
Building or uploading a package does not deploy the required server support.

| Account | ZIP in `dist/` | Connector |
| --- | --- | --- |
| Reefy Dev | `reefy-dev-claude.zip` | `https://reefy.dev/mcp` |
| Reefy | `reefy-claude.zip` | `https://reefy.ai/mcp` |

1. Open [Plugins in Claude](https://claude.ai/plugins) and choose **Add**,
   then **Upload plugin**. Select the ZIP for your account. Organization
   policies can restrict uploads or require an administrator.
2. Choose **Connect** on the plugin. If Claude opens **Add custom connector**,
   check the prefilled server URL against the table and select **Continue**.
   Claude may initially select **No sign-in**.
   Choose **Sign in now**, then **Register automatically** for automatic
   registration (DCR). Leave request headers empty and choose **Add**.
3. Sign in to the matching Reefy account and review permissions. Never paste
   a key into chat or add a duplicate connector. If registration fails before
   consent, check the deployment's callback support before retrying **Connect**.
4. Try **Show my Reefy computers** and **What apps can I run?** before
   authorizing any changes. Confirm that only the intended account is visible.

For local Claude Code testing, extract the ZIP and run
`claude --plugin-dir ./dist/reefy-dev-claude` from the repository root.
Use `/mcp` to check the connection and authenticate. Use a clean profile
without a second Reefy installation.

Claude checks running operations while the conversation is active. If it
cannot wait, reply **Continue setup** in that conversation to check the same
operation. Only verified app readiness warrants an **Open app** action.
After startup, use the returned owner link directly. An embedded card may
fail to display even if the app is ready. The
package makes no promise of background events, spoken callbacks or UI cards.

## GitHub bundle for directory review

The production bundle in [plugins/reefy](../../plugins/reefy) is generated
from the same inputs as the production ZIP. Run `python tools/sync_workspace.py`
after changing shared content or provider guidance. CI compares every file
with the production renderer. The dev connector stays in the test ZIP.
The ChatGPT workspace catalog still lists only its existing dev package.

Before submitting, confirm that Anthropic's directory preview resolves the
plugin root containing `.claude-plugin/plugin.json`, `.mcp.json` and both
skills. Check that the publisher displays as Reefy. A GitHub merge alone
does not submit the plugin for review.

## Build and verify

Run from the repository root with Python 3.12+, pytest and Claude Code.

```sh
python -m pytest -q --junitxml=dist/tests.xml
python tools/build.py
(cd dist && shasum -a 256 -c SHA256SUMS)
for package in reefy-dev-claude reefy-claude; do
  python -m zipfile -e "dist/$package.zip" "dist/$package"
  claude plugin validate --strict "dist/$package"
done
```

The build uses the existing release version and records the commit and ZIP
checksums in `dist/provenance.json`. Shared instructions live under
`shared/skills/`. A `{{host:operation-status}}` marker, for example, pulls in
`guidance/operation-status.md` for the selected host. Keep common behavior in
the shared source and generate the packages with the normal build.

Package tests cover manifest layout, the single connection, the shared
references, consent and resume guidance, and reproducibility. Before release,
use a disposable account and approved fixtures to check fresh upload, OAuth
allow and deny, tool discovery, cancellation, resumed installation without
duplicates, private app updates with saved data, app opening and cleanup on
each supported client. Offline checks cannot establish live acceptance.

See Anthropic's [plugin guide](https://support.claude.com/en/articles/13837440-use-plugins-in-claude),
[remote connector setup](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)
and [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference).
