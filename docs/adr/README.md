# Architecture Decision Records

Point-in-time records of **why** a non-obvious decision was made. ADRs are history, not live state - read the relevant one when working in that area; **don't preload all of them**, and verify against the actual code (an ADR may have been superseded).

All ADRs here are **STARTER ADRs** (`ADR-PY-S0x`) - cross-cutting decisions **portable across SAID Python projects** (repository anatomy, stack, patterns). This is a starter template, so it ships **no application ADRs**: project- and product-specific decisions live in **feature specs** (`docs/features/<FEAT>-<NN>.md`) or in your own `ADR-PY-00x` records.

## Quick Reference

| Load this                          | When you need to                              |
|------------------------------------|-----------------------------------------------|
| ADR-PY-S01-repository-structure    | Understand project layout                     |
| ADR-PY-S02-python-project-setup    | Understand stack and tooling choices          |
| ADR-PY-S03-feature-structure       | Create a new feature module                   |
| ADR-PY-S04-versions-and-upgrades  | Stamp or read the starter's release; walk its upgrade playbooks |
| ADR-PY-S05-dependency-injection    | Wire cross-feature deps, test with fakes      |
| ADR-PY-S06-pure-service-modules    | Wrap an external API (storage, payments, ...) |
| ADR-PY-S07-release-procedure       | Release this repo: tag, landing branch, push, done |

## Index

| ADR        | Topic                        |
|------------|------------------------------|
| ADR-PY-S01 | Repository structure         |
| ADR-PY-S02 | Python project setup         |
| ADR-PY-S03 | Feature structure            |
| ADR-PY-S04 | Versions and upgrades        |
| ADR-PY-S05 | Dependency injection         |
| ADR-PY-S06 | Pure service modules         |
| ADR-PY-S07 | Release procedure            |

## Naming

- **ADR-PY-S0x** = STARTER ADR - cross-cutting, portable across SAID Python projects.
- **ADR-PY-00x** = Project- / application-specific decisions.

## Creating a new ADR

1. Propose the next sequential number (separate sequences for STARTER ADRs and application ADRs).
2. Use `template.md`.
3. Create an ADR when the decision **affects multiple features or is hard to reverse**. Record the decision and its *why*; link the feature / working notes that drove it.
4. **Cross-reference** related ADRs in the Related section.
5. **After landing:** add a row to the Index (and Quick Reference). Don't list an ADR file that doesn't exist (**no dangling pointers**).
