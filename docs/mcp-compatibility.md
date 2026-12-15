# Reefy MCP API compatibility

The existing Reefy tool contracts served at `/mcp` are Reefy API v1. This is a compatibility policy, not a new wire field or endpoint. Existing clients keep using `/mcp` without migration.

Three versions have distinct purposes:

- MCP protocol version: the transport/protocol version negotiated by the client and server.
- Reefy API compatibility generation: the published tool contracts, currently v1.
- Plugin package version: the distributed manifest, instructions and assets.

## Stable published contracts

Preserve existing tool names, accepted inputs, output fields, permission requirements and behavior for published packages. A plugin package version bump alone does not authorize a breaking MCP API change. Endpoint domains select the deployment; paths and contract behavior stay the same across dev and production.

Compatible improvements can fix implementation errors without violating documented behavior. Additive changes must remain usable by existing clients and preserve their assumptions. Do not turn an optional input into a required one, remove a result field, change its type or meaning, broaden side effects, or silently require another permission on an existing tool.

For a breaking change, introduce a separately named tool and retain the original contract while published packages depend on it. Publish and test updated guidance before moving users to the replacement. Deprecation does not immediately remove the old tool; removal requires an explicit migration plan and approval.

The existing tools are not renamed with a version suffix retroactively. No `/mcp/v1` path or additional OAuth scope is introduced by this policy. Future breaking tools need their own approved names and documented compatibility impact.

## Release checks

Keep synthetic contract tests for published tools. Before a hosted release, validate old installed package behavior as well as the current package. Include negative authorization cases and side-effect checks. Record the package revision and compatible API generation in release validation. Refresh or rescan changed definitions using the host's supported process.

Only claim real ChatGPT acceptance after testing in that host. Package validation cannot establish event continuation, account linking or device readiness. Keep account-specific results outside the distributed package.

## Cached tools and retirement

Treat package rollout, tool discovery and live calls as separate events. [OpenAI's review process](https://developers.openai.com/plugins/deploy/app-review) can remove a definition on scan while additions and edits await checks. Do not assume simultaneous refresh across ChatGPT, Claude, existing conversations or private ZIP installs.

1. Inventory published skills, cached signatures, grants and actual working behavior. Preserve working contracts under the rules above.
2. For a placeholder that has always refused calls, obtain explicit approval before retiring or enabling it. When retiring it, remove it from discovery but keep a safe error for cached callers. Identify the replacement workflow and state that nothing ran. Never translate an old call into a new write automatically.
3. When enabling a placeholder, document any required inputs, permissions and retry semantics. Old calls must remain harmless. Require fresh consent for any new authority and never silently widen existing grants.
4. Test discovery, an old call with the original grant, a new authorized call, retries and denial cases. Verify side effects independently. Check both hosts after refreshing metadata. Update the package only if its own instructions, settings or assets need to change.

For the old project workflow, migrate preparation to `prepare_private_app_project` after `ensure_development_service`. Replace `deploy_app_project` with `publish_private_app_project` followed by `get_private_app_project_operation` for the returned operation ID. This also replaces `get_app_project_deployment` for new builds. Do not reuse legacy deployment IDs. After publication, use `install_private_app` or `update_private_app` for an authorized run request and verify readiness via `get_operation`.
