# Feature specs

Feature specs and append-only task logs live here.

## File pattern

- `<FEAT>-<NN>.md` - feature spec (per `template.md`)
- `<FEAT>-<NN>.tasks.md` - append-only task log (per `template-tasks.md`)
- Sub-phased variant: `<FEAT>-<NN>-<slug>.md` (for example `PROJ-02-widgets.md`)

## Discover features

`ls docs/features/*.md` - the file list is the registry. No central index (no drift).

Feature authoring per the SAID workflow:

- **New feature**: `/said:architect <scope-path>` - Phase 2 (Architect) generates the spec + initial task log from a `scope.md`
- **New task on an existing feature**: `/said:add-task <feature-id> [bug] [priority=High|Medium|Low]`
- **Implement**: `/said:impl <task-id>` - drives Phase A (Classify + Inventory) -> Phase B (Implement) -> Phase C (Verify + close)

## Related

- `template.md` - feature-spec stencil
- `template-tasks.md` - task-log stencil + authoring discipline + the working-folder-vs-task-body rule
- `docs/adr/README.md` - ADR registry (decisions + relationships)
- `docs/qa/feature-qa-checklist.md` - the `R-GATE-*` definitions a task's Acceptance cites
