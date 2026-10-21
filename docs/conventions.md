# Python server conventions

## Scope and project choices

This starter uses Python >=3.12, FastAPI, Pydantic v2, SQLAlchemy async and the official MCP SDK. Python 3.12 is the compatibility floor; `.python-version` and Docker currently select 3.13. A newer Python release is not an implicit support-floor change. `uv.lock` records the dependency versions actually exercised.

Our choices are uv, Ruff, strict mypy, constructor injection, feature-local schemas and a single service shared by HTTP/MCP. These are project policies, not universal Python requirements. Prefer simple composition, small functions and explicit boundaries; avoid speculative abstractions. Type public functions, document public behavior and test observable contracts. Keep inheritance shallow (at most two application-defined levels); do not add a second typechecker or packaging workflow without changing the project contract.

## Structure and dependency injection

Each `server/src/app/features/<name>/` contains `schema.py`, `service.py`, optional `models.py`, and optional `api.py` / `tools.py`. Tests mirror features under `server/tests/features/`. See ADR-PY-S03 for structure and ADR-PY-S05 for injection.

- Services receive collaborators through constructors. Router/tool factories receive the service; adapters contain transport logic, not business rules.
- HTTP wiring belongs to `create_app()` in `app/main.py`; MCP wiring belongs to `build_server()` in `app/mcp_server.py`. Both accept test overrides and expose no module-level app/server.
- Features never import another feature's service/router/tools or global settings, engine or client. Shared schema types may cross features; inject behavior through the root.
- Read environment settings only in `config/`. Domain-agnostic utilities belong in `lib/`, not domain rules. Avoid mutable module state and unexplained numeric constants.
- Use absolute imports for shared application modules and relative imports inside a feature; Ruff sorts standard-library, third-party and application groups. Prefer precise types; use `Any` only at genuinely dynamic library boundaries.

## HTTP and validation

Router factories mount under `/api/v1/<feature>`. Declare typed inputs and explicit response models; `UserOut` demonstrates safe ORM projection. `AppError` maps to `{error, code}` at its status; validation uses the 422 `{error, code, details}` envelope. Authentication 401 responses include `WWW-Authenticate: Bearer`. The API rules are in `ux/feature-ux-rules.md`.

Registration, login and refresh models use `extra="forbid"`; unexpected fields, including privilege and stored-hash fields, return 422. OpenAPI advertises `additionalProperties: false`. This is a request-boundary policy, not global strict mode. String credentials reject JSON numbers; email normalization trims/lowercases after validation. Pydantic's ordinary documented coercion remains for other fields. Settings deliberately accept environment strings and ignore unrelated dotenv keys; response models deliberately project only their declared fields. Choose stricter field types explicitly when a new field's contract needs them.

Password and refresh-request fields, the signing key and database URL are excluded from `repr` and model serialization. Access/refresh response tokens hide from `repr` but intentionally serialize to authenticated clients. These are diagnostic safeguards, not encrypted storage: attributes remain accessible. Do not log request bodies, authorization headers, settings objects, token response dumps or raw validation errors. `hide_input_in_errors` suppresses printed inputs, not `ValidationError.errors()` / `.json()`; diagnostic callers must omit inputs/context or use a field allowlist. Public validators must not embed secret values in messages. SQLAlchemy hides bound parameters even with SQL echo enabled; never interpolate secrets into SQL text.

`load_settings()` runs in each composition root. Non-development/test environments reject placeholder or short signing keys; token lifetimes must be positive. Tests isolate process environment and dotenv sources independently. `_env_file=None` alone does not isolate environment variables.

## Password storage and workers

New passwords use Argon2id with 19 MiB memory, time cost 2 and parallelism 1, the OWASP minimum configuration selected here. Benchmark before raising costs in a deployment. bcrypt is verification-only compatibility for existing credentials. A successful active-user login upgrades a legacy hash; wrong, missing or inactive accounts never trigger a stored upgrade. Unknown accounts verify against a public dummy Argon2 hash, not a factory-time hash. Because a bcrypt check costs about ten times an Argon2 check at these parameters, every credential check also pays the other family's dummy check (`equalize_legacy_timing`, on by default): a legacy account, an upgraded account and an unknown email cost the same, so timing does not reveal which emails still hold a bcrypt hash. Turn the padding off in the composition root only once no bcrypt hash remains; `test_timing_padding.py` pins the call counts rather than wall-clock ratios. The padding sets every check at about the bcrypt cost (roughly 265 ms at cost 12), so two workers allow about seven password checks per second per app instance; a successful legacy login adds the upgrade hash on top.

The existing password policy remains: registration requires at least eight characters with uppercase, lowercase and a digit; both registration and login accept at most 72 UTF-8 bytes. That ceiling preserves legacy bcrypt compatibility; it is not an Argon2 limit or a general password recommendation.

Each HTTP app owns a two-token password limiter, injected into its auth service. At the selected costs this bounds Argon2 working memory to 38 MiB, excluding thread/library overhead. Multiply by app instances and worker processes; this is not a host-wide limit. Stored Argon2 hashes above the configured memory/time/parallelism budget fail closed; changing the cost policy requires coordinating verification bounds and migration tests. Existing bcrypt verification retains its encoded cost. All hash/verify/upgrade/dummy work uses the same limiter.

`lib/workers.py` runs synchronous expensive work outside the event loop. A queued operation can cancel before it starts. Once a thread runs, it cannot be killed: cancellation drains it before releasing capacity and then propagates. Shutdown/deadlines must allow that cleanup time. This bounds execution, not request volume; deployment admission control is separate. Cheap synchronous computation does not need offloading; blocking I/O or expensive computation does. Threads are not a universal CPU-parallelism solution under the GIL.

Password upgrades conditionally replace the hash that was verified. A lost comparison re-reads and verifies the new credential, with bounded retries; it never accepts a superseded password or overwrites a concurrent replacement. A login that needs no upgrade still re-reads the row once, so the returned user reflects the hash and active flag that were verified; this costs one extra query per login. Authentication returns only after the upgrade transaction commits. Registration hashes before it opens a session, so a request queued for a worker never holds a pooled connection. Hash parsing failures return sanitized invalid-credential errors.

Executable cases: `server/tests/features/auth/test_password_migration.py`, `test_password_races.py`, `test_password_cancellation.py`, `test_upgrade_failures.py`, and `test_validation_policy.py`.

## Async database and transactions

Build an engine/session factory in the composition root and inject the factory. An `AsyncSession` is mutable transaction state: one session per concurrent task, never one session shared through `gather` or `TaskGroup`. Each unit of work owns its session and transaction. `session_scope()` commits successful writes, rolls back ordinary errors, and closes the session on every exit; closing rolls back an outstanding transaction on cancellation. Do not commit inside a helper when its caller owns the unit of work.

`expire_on_commit=False` keeps loaded attributes readable after commit; it does not eagerly load relationships or promise freshness. Query the response data while the session is open: use `selectinload`, explicit `refresh`, or explicit awaited attribute access where needed. Prefer `lazy="raise"` for relationships whose accidental I/O should fail immediately. Project to a response model before detachment when relationships/deferred columns are involved. The auth model's returned scalar attributes are already loaded; adding a relationship changes that assumption.

- SQLite/aiosqlite is the local default. In-memory tests share a connection and are not proof of independent-transaction concurrency; race tests use file SQLite and PostgreSQL.
- PostgreSQL/asyncpg is selected through `DATABASE_URL`. Initializers coordinate `create_schema()` through a transaction-scoped advisory lock with a 30-second wait limit. External DDL tools do not participate.
- `create_all` creates missing tables; it does not migrate existing tables. Alembic is not wired into this starter. Introduce a reviewed migration strategy before evolving a deployed schema.
- `UTCDateTime` rejects naive writes, normalizes aware writes to UTC, and restores UTC offsets on SQLite loads.
- Docker defaults to `/app/data/app.db` under UID 1000. Persist a writable `/app/data` volume for single-instance SQLite; use PostgreSQL for shared multi-replica data.

Executable examples: `server/tests/examples/test_async_contracts.py` demonstrates distinct concurrent sessions, commit/rollback/cancellation and test-only eager-loaded relationships serialized after detachment. It adds no application tables or business feature.

## Lifespan, concurrency and cancellation

HTTP lifespan creates the schema and disposes only the engine the factory owns, including startup failure. MCP registers an SDK lifespan with the same ownership rule. Injected session factories remain caller-owned. Resource disposal belongs in `finally`, shielded where necessary to finish cleanup; never turn cancellation into a success or ordinary unhealthy result.

`httpx.ASGITransport` does not run lifespan. The executable client fixture in `server/tests/conftest.py` explicitly enters `app.router.lifespan_context(app)` around `AsyncClient`. `test_http_client_enters_lifespan` in the async examples exercises an initially empty owned database. `server/tests/test_lifecycle.py` tests owned versus external engines and exceptional exits. Direct service/tool unit tests do not substitute for those integration tests.

Use `TaskGroup` for related children that should cancel together when one fails. Use `gather` only when its different failure semantics are intended; it does not automatically cancel siblings on an ordinary child exception. The health service has one dependency probe, so it needs no runtime fan-out. Never leave unowned fire-and-forget tasks; retain and join tasks within an owner lifetime.

Use scoped deadlines around external work. The health DB probe has a two-second deadline; timeout becomes a sanitized unhealthy dependency result, while external cancellation propagates. Timeout cancellation may wait for cleanup, so it is not a hard wall-clock kill. Async examples execute both timeout and cancellation paths.

## Exceptions and logging

Catch specific exceptions for domain recovery. `AppError` messages are public-safe by contract, never raw external exception strings. Bare `except:` and swallowed cancellation/process-exit exceptions are forbidden.

Broad catches are allowed at named last-resort boundaries: HTTP sanitizes unexpected failures to 500 and logs the exception class plus a value-free frame summary (file, line and function of the last five frames, never the message or locals); its outer wrapper prevents the ASGI host from logging the raw HTTP exception. The wrapper covers HTTP scopes only; lifespan and websocket failures reach the host unchanged. Health probes convert unexpected dependency failures to a generic unavailable result. Transaction cleanup rolls back then rethrows. Worker cleanup drains a failed worker while preserving the caller's cancellation. Do not generalize these exceptions into catch-all business logic.

The supplied Makefile/Docker launches disable Uvicorn's query-bearing access logger with `--no-access-log`; the application logger still records method, path, status and duration, not query strings or bodies. Preserve that option or provide equivalent redaction when launching Uvicorn another way. `server/tests/test_host_logging.py` probes both supplied command configurations against a real host. Paths can contain identifiers: avoid putting secrets in URLs, and review route/logging policy before adding sensitive path parameters. Diagnostic depth is deliberately limited; add explicit safe telemetry rather than enabling raw tracebacks with credential-bearing exceptions.

## MCP contract

A feature's tools factory returns a frozen dataclass of async callables over its service. `ok()` accepts a JSON object and emits both `structured_content` and equivalent serialized JSON text. `err()` emits a text `{error, code}` envelope with `is_error=True` and no success structured payload. Tool names use `<feature>_<action>`.

The root converts this envelope into the SDK's `CallToolResult`. The registered health return annotation is `Annotated[CallToolResult, HealthResponse]`: SDK 2.3.0 publishes the health model's `outputSchema` and validates successful `structuredContent`. It does not publish the SDK envelope as the payload schema. Domain errors bypass the success schema; invalid successful output is a tool execution error. This is version-specific SDK behavior and must be rechecked on upgrades.

For tool inputs, define constraints in the feature schema and carry them to the registered typed parameters. SDK argument validation errors differ from domain errors returned by `err()`. A Pydantic model parameter may nest arguments under its parameter name; inspect the discovered schema rather than assuming flattening. Mutating tools need duplicate-application protection; the shipped health tool is read-only.

The executable reference is `server/src/app/mcp_server.py`, not a partial composition sketch. Direct tool tests cover the adapter; `server/tests/test_mcp_server.py` checks registration/structured payloads; `server/tests/test_mcp_stdio.py` runs actual subprocess handshakes, schema validation, healthy/degraded/domain-error/invalid-output cases and text equivalence. The locked SDK diverts stray stdout to stderr; the SQL-echo transport regression verifies protocol-only stdout. Keep application logging off stdout rather than relying on this behavior in another transport/version.

## Reproducible tooling and gates

`server/pyproject.toml` owns runtime dependencies and the development dependency group. Dev tools are not an installable package extra. `make setup` uses `uv sync --locked --group dev`; Makefile commands use `uv run --locked --group dev`. Docker uses `uv sync --locked --no-dev`.

`--locked` verifies project/lock freshness and refuses to update the lock. `--frozen` skips that freshness check; it is not equivalent. After intentionally changing package metadata or dependencies, run `uv lock`, review the diff, and commit metadata plus lock together when authorized. Do not regenerate a lock merely to make verification green. Negative tests in `server/tests/test_locked_tooling.py` prove stale setup/quality/OpenAPI commands fail without lock mutation.

From `server/`:

```bash
make setup
make pre-commit
make openapi
uv run --locked pytest --postgres
uv run --locked pytest tests/examples tests/test_mcp_stdio.py
```

The PostgreSQL cases require Docker and create/remove only their own disposable containers. The ordinary test run explicitly skips them. `make pre-commit` runs `format-check`, lint, strict typing and tests. `make format` intentionally rewrites files; it is not verification. Run compatibility tests on Python 3.12 as well as the selected runtime; metadata/linters alone do not prove compatibility.

No commits without an explicit request. Keep the root README an overview and the server README a pointer to runnable service guidance, without duplicate instructions.

## Official references

Reviewed 2026-10-21; consult the locked dependency behavior when a rolling documentation page differs.

- [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): Argon2id costs and legacy bcrypt limits.
- [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/): Argon2-based password storage; this starter uses argon2-cffi directly rather than requiring the tutorial's wrapper.
- [SQLAlchemy asyncio](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html): per-task sessions, explicit loading and engine disposal.
- [HTTPX transports](https://www.python-httpx.org/advanced/transports/): ASGI lifespan is caller-owned.
- [Python 3.12 asyncio tasks](https://docs.python.org/3.12/library/asyncio-task.html): structured concurrency, cancellation and deadlines.
- [AnyIO threads](https://anyio.readthedocs.io/en/stable/threads.html): thread capacity and cancellation limits.
- [Pydantic configuration](https://pydantic.dev/docs/validation/latest/api/config/) and [strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/): extras, coercion and diagnostic limits.
- [uv synchronization](https://docs.astral.sh/uv/concepts/projects/sync/) and [dependency groups](https://docs.astral.sh/uv/concepts/projects/dependencies/): locked versus frozen and development groups.
- [MCP tools, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools): pinned object-shaped structured-output/text compatibility contract exercised by the stdio tests, not a claim that this is the newest protocol revision.
