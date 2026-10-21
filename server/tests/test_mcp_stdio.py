"""Exercise the actual stdio entry point with SQL echo enabled."""

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path


async def test_database_echo_keeps_stdout_jsonrpc(tmp_path: Path) -> None:
    env = {
        **os.environ,
        "ENVIRONMENT": "test",
        "DATABASE_URL": f"sqlite+aiosqlite:///{tmp_path / 'mcp.db'}",
        "DATABASE_ECHO": "true",
    }
    with tempfile.TemporaryFile(mode="w+") as errors:
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-m",
            "app.mcp_server",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=errors,
            env=env,
        )
        assert process.stdin is not None and process.stdout is not None

        async def exchange(message: dict[str, object]) -> dict[str, object]:
            process.stdin.write((json.dumps(message) + "\n").encode())
            await process.stdin.drain()
            while True:
                line = await asyncio.wait_for(process.stdout.readline(), timeout=15)
                assert line, "MCP server closed stdout before replying"
                response = json.loads(line)
                if response.get("id") == message["id"]:
                    return response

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
            response = await exchange(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "health_check", "arguments": {}},
                }
            )
            result = response["result"]
            assert result["isError"] is False
            assert json.loads(result["content"][0]["text"])["status"] == "healthy"
        finally:
            process.stdin.close()
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
            except TimeoutError:
                process.kill()
                await process.wait()
        errors.seek(0)
        assert "SELECT 1" in errors.read()
        assert process.returncode == 0
