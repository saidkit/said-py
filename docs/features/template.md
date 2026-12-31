# <FEAT>-<NN>: [Feature Name]

**Surface:** `<api | mcp | none>`

<!-- Surface: write the line only when the feature differs from the lane's `SAID.surface:`; no line = the lane's medium.
     `none` = the feature ships no endpoint and no tool (an internal library): the lane's Checker skips it. An `api` feature
     is gated against the `api` section of `docs/ux/feature-ux-rules.md`, an `mcp` feature against its `mcp` section. -->

## Purpose
[Who is stuck today, on what, and what changes for them once this is built. One short paragraph.]

## Non-goals
- [What a reader could expect here and will not get.]

## Sources
<!-- At most five: the documents that rule this feature (an ADR, a UX rule file, an upstream spec, a decision ledger, a sibling feature). -->
- `docs/adr/ADR-PY-S0x-topic.md` - [a record of the starter: why it rules this feature]
- `docs/adr/ADR-<LANE>-00x-topic.md` - [a record of this lane: why it rules this feature]

## Requirements
<!-- One line a requirement: the end state seen from outside, present tense, never how it is built, with every surface
     where it shows (an HTTP endpoint, an MCP tool, a command, stored data, a document). Then the line `Breaks when:`,
     written before the build: what a user, a caller or the operator sees when it does not hold, the outcome that
     green tests would most likely let through. Then one to three acceptance lines, each a thing to observe; every
     surface the requirement names is in one of them. A number is never reused; a later
     requirement takes the next one.
     Name a surface exactly: an endpoint by its method, path, status and body; an MCP tool by its name, input, output
     and side effects; stored data by what is kept and where; an external API by what it is used for and how it signs in.
     A limit (response time, throughput) is a requirement with its number. -->
- **REQ-PROJ01-01-list-has-a-search - [What is true once this is built, on which surfaces, with the rule that governs it, if any.]**
  - Breaks when: [what this person then sees, gets or loses, in one line.]
  - [ ] [On surface A the user does X and sees Y; surface B, the command, prints Z.]
  - [ ] [The near miss: what must not happen.]
- **REQ-PROJ01-02-list-shows-the-owner - [The next end state, and where it shows.]**
  - Breaks when: [the outcome for a person, never the fault in the code.]
  - [ ] [How a reader of this line alone checks it.]
