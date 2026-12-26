# Surface contracts - said-py

A non-visual lane still ships a `docs/ux`: its content is the **surface contract** the consumer actually
meets - endpoints and the error envelope for `api`, tool schemas and the result envelope for `mcp` - not
screens. The lane's declared reviewer gates that contract instead of a browser walk.

## Files

- `feature-ux-rules.md` - the surface-contract rule registry, one `SC-HEADER` section per surface (`api`,
  `mcp`), each ending in its recipe-form Checker block (`api-schema`, `mcp`). Engine consumers:
  `said:architect`, `said:add-task`, `said:impl`, the reviewer gate.

## The roll-time surface pick

The registry carries both surfaces; a lane declares **one** in its `CLAUDE.md` `## Lane` block and names the
matching reviewer:

| Deployment | `SAID.surface` | `SAID.reviewers` |
|---|---|---|
| Hosted HTTP service (the starter default) | `api` | `[api-schema]` |
| stdio MCP tool server | `mcp` | `[mcp]` |

Only the declared surface's `SC-HEADER` token is echoed; the other section stays in the file as the contract a
later flip adopts. A feature that bears no surface (a Developer Story on the data layer) sets `**Surface:** none`
in its spec and the reviewer gate records SKIP for it.

## Proof of load

A consumer LOADs the registry WHOLE and echoes `<token>, <N> rules` for its surface before reasoning over the
rules. The count is the number of `- **R-<SURFACE>-NN**` entries in that section; a missing or wrong header is a
remark, and the rules read still stand. Never grep a single row.
