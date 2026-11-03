# ADR-PY-S06: Pure Service Modules for External APIs

**Date:** 2026-10-20
**Status:** Accepted
**Deciders:** Development Team

## Rule

**When a module wraps an external API (object storage, a payment provider, a spreadsheet API) but has no MCP tools or HTTP routes of its own** - create a pure service module in `features/`: no router, no tools, no request schemas.

## Directory Structure

- `features/<api-name>/`
  - `__init__.py`
  - `schema.py` - Client protocol, request/response shapes (Pydantic or dataclasses)
  - `service.py` - All functions accept the client as the first parameter
- `tests/features/<api-name>/`
  - `test_service.py` - Tests with a fake client object

This is a standard feature directory (ADR-PY-S03) that happens to have no layer-specific entry point. It is not an exception - ADR-PY-S03 says "not every feature needs every file."

## How to Write the Service

Every function takes the API client as its first parameter. Never create module-level clients.

```python
# features/storage/service.py
async def get_storage_client(credentials_path: str) -> StorageClient:
    """Authenticate once, in the composition root; return the client."""
    ...

async def upload_file(client: StorageClient, bucket: str, key: str, data: bytes) -> UploadResult:
    ...

async def list_files(client: StorageClient, bucket: str, prefix: str) -> list[FileEntry]:
    ...
```

## Fallback Wrapper

External APIs fail. Provide a typed fallback wrapper that catches only API errors:

```python
async def with_api_fallback[T](
    api_op: Callable[[], Awaitable[T]],
    fallback: Callable[[], Awaitable[T]],
) -> FallbackResult[T]:
    try:
        return FallbackResult(value=await api_op())
    except Exception as e:
        if is_external_api_error(e):
            return FallbackResult(value=await fallback(), warning=f"API unavailable: {e}. Used fallback.")
        raise
```

**Error discrimination lives in the API module**, not in consumers. Check the error type or its structured fields (a numeric `code`, an `errors` list), never message strings.

## How Consumers Use It (via DI)

Consumers declare the functions they need as a `Protocol`; the composition root wires them (ADR-PY-S05).

```python
# features/uploads/api.py - declares what it needs
class UploadDeps(Protocol):
    async def get_storage_client(self, credentials_path: str) -> StorageClient: ...
    async def upload_file(self, client: StorageClient, bucket: str, key: str, data: bytes) -> UploadResult: ...

# main.py - wires real implementations
from app.features.storage import service as storage
uploads = create_uploads_router(settings, deps=storage)
```

## How to Test

Pass a fake client object - no network calls:

```python
class FakeStorageClient:
    def __init__(self) -> None:
        self.uploads: list[tuple[str, str]] = []

    async def upload(self, bucket: str, key: str, data: bytes) -> str:
        self.uploads.append((bucket, key))
        return f"https://example.invalid/{bucket}/{key}"

async def test_upload_file() -> None:
    client = FakeStorageClient()
    result = await upload_file(client, "bucket", "key", b"data")
    assert result.url.endswith("/bucket/key")
    assert client.uploads == [("bucket", "key")]
```

## DO / DON'T

| DO | DON'T |
|----|-------|
| Accept the client as the first parameter | Create module-level clients |
| Export `is_external_api_error` for consumers that need it | Catch errors by message string |
| Keep all API-specific logic in the service module | Leak API response shapes into router code |
| Import another feature's `schema.py` for types | Import another feature's `service.py` from routers or tools |

## Related

- ADR-PY-S03 (feature structure - pure service modules are features without entry points)
- ADR-PY-S05 (DI mechanics - how consumers wire these services)
