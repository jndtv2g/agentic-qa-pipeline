# Provider MCP snippets (opt-in)

The root `.mcp.json` only starts the test runners. Merge the snippets for the providers your
`qa-pipeline.config.yaml` names into your own `.mcp.json` (project) or add them with
`claude mcp add`. If your Claude app already has the provider as a connector, you don't need
the snippet: the skills discover tools by searching, not by a fixed prefix.

Secrets come from the environment (`${VAR}`), see `.env.example`. Remote servers (Linear,
Atlassian) sign in through OAuth in the browser; you complete that yourself.
Check each provider's docs for the current endpoint before relying on these.
