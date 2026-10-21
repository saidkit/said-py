"""Supplied Uvicorn launches must not log query-string credential values."""

import asyncio
import json
import os
import shlex
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from httpx import AsyncClient, TransportError

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("launch", ["make", "docker"])
async def test_host_omits_query_values(tmp_path: Path, launch: str) -> None:
    if launch == "make":
        command = shlex.split(subprocess.check_output(["make", "-n", "dev"], cwd=ROOT, text=True))
        command = command[command.index("uvicorn") :]
    else:
        line = next(
            line
            for line in (ROOT / "Dockerfile").read_text().splitlines()
            if line.startswith("CMD ")
        )
        command = json.loads(line.removeprefix("CMD "))
    args = command[1:]
    if "--reload" in args:
        args.remove("--reload")
    for option in ("--host", "--port"):
        if option in args:
            index = args.index(option)
            del args[index : index + 2]
    env = {
        **os.environ,
        "ENVIRONMENT": "test",
        "DATABASE_URL": f"sqlite+aiosqlite:///{tmp_path / 'host.db'}",
        "LOG_LEVEL": "INFO",
    }
    sentinel = "QuerySecretSentinel987"
    with socket.socket() as listener, tempfile.TemporaryFile(mode="w+") as log:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-m",
            "uvicorn",
            *args,
            "--fd",
            str(listener.fileno()),
            pass_fds=(listener.fileno(),),
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=log,
        )
        try:
            async with AsyncClient(
                base_url=f"http://127.0.0.1:{listener.getsockname()[1]}", timeout=1
            ) as client:
                for _ in range(100):
                    try:
                        response = await client.get("/", params={"refresh_token": sentinel})
                        assert response.status_code == 200
                        break
                    except TransportError:
                        await asyncio.sleep(0.05)
                else:
                    pytest.fail("host did not become ready")
        finally:
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), 5)
            except TimeoutError:
                process.kill()
                await process.wait()
        log.seek(0)
        output = log.read()
    assert process.returncode in (0, -15)
    assert "GET / -> 200" in output
    assert sentinel not in output
