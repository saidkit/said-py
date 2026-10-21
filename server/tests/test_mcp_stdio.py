"""Exercise real stdio framing, schemas, errors and SQL echo."""

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from mcp.types import JSONRPCMessage, ServerNotification
from pydantic import TypeAdapter


async def exercise_stdio(tmp_path: Path, mode: str, contamination: str = "") -> None:
    database = tmp_path / ("missing/db.sqlite" if mode == "degraded" else "mcp.db")
    env = {
        **os.environ,
        "ENVIRONMENT": "test",
        "DATABASE_URL": f"sqlite+aiosqlite:///{database}",
        "DATABASE_ECHO": "true",
    }
    command = (
        ["-m", "app.mcp_server"]
        if mode in ("healthy", "degraded")
        else [str(Path(__file__).with_name("mcp_scenarios.py")), mode]
    )
    if contamination:
        noise = 'print(\'{"not":"jsonrpc"}\', flush=True)'
        run = "import runpy; runpy.run_module('app.mcp_server', run_name='__main__')"
        command = ["-c", f"{noise}; {run}" if contamination == "prefix" else f"{run}; {noise}"]
    with tempfile.TemporaryFile(mode="w+") as errors:
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            *command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=errors,
            env=env,
        )
        assert process.stdin is not None and process.stdout is not None

        protocol = TypeAdapter(JSONRPCMessage)
        notifications = TypeAdapter(ServerNotification)

        def decode(line: bytes) -> dict:
            return protocol.validate_json(line, strict=True).model_dump(
                by_alias=True, exclude_none=True
            )

        async def exchange(message: dict[str, object]) -> dict:
            process.stdin.write((json.dumps(message) + "\n").encode())
            await process.stdin.drain()
            async with asyncio.timeout(15):
                while True:
                    line = await process.stdout.readline()
                    assert line, "MCP server closed stdout before replying"
                    response = decode(line)
                    if "id" in response:
                        assert response["id"] == message["id"], "Unexpected response id"
                        assert "result" in response or "error" in response
                        return response
                    notifications.validate_python(response, strict=True)

        try:
            initialized = await exchange(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-11-25",
                        "capabilities": {},
                        "clientInfo": {"name": "test", "version": "1"},
                    },
                }
            )
            assert "result" in initialized
            process.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
            await process.stdin.drain()
            listing = await exchange(
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
            )
            tool = listing["result"]["tools"][0]
            assert tool["name"] == "health_check"
            schema = tool["outputSchema"]
            assert "status" in schema["properties"] and "content" not in schema["properties"]
            Draft202012Validator.check_schema(schema)
            response = await exchange(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {"name": "health_check", "arguments": {}},
                }
            )
            result = response["result"]
            if mode in ("healthy", "degraded"):
                assert result["isError"] is False
                payload = result["structuredContent"]
                Draft202012Validator(schema).validate(payload)
                assert json.loads(result["content"][0]["text"]) == payload
                assert payload["status"] == mode
            else:
                assert result["isError"] is True
                assert result.get("structuredContent") is None
                if mode == "error":
                    assert json.loads(result["content"][0]["text"])["code"] == "DEPENDENCY_MISSING"
        finally:
            process.stdin.close()
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
            except TimeoutError:
                process.kill()
                await process.wait()
        async for line in process.stdout:
            response = decode(line)
            assert "id" not in response, "Unexpected response after shutdown"
            notifications.validate_python(response, strict=True)
        errors.seek(0)
        if mode == "healthy":
            assert "SELECT 1" in errors.read()
        assert process.returncode == 0


@pytest.mark.parametrize("mode", ["healthy", "degraded", "error", "invalid"])
async def test_stdio_contract(tmp_path: Path, mode: str) -> None:
    await exercise_stdio(tmp_path, mode)


@pytest.mark.parametrize("contamination", ["prefix", "suffix"])
async def test_stdout_contamination_is_rejected(tmp_path: Path, contamination: str) -> None:
    with pytest.raises(ValueError):
        await exercise_stdio(tmp_path, "healthy", contamination)
