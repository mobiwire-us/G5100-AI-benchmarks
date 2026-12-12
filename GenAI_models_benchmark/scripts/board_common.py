"""Shared config loading and SSH helpers for board scripts."""
from __future__ import annotations

import os
import socket
from pathlib import Path
from typing import Any

import paramiko
import yaml

ROOT = Path(__file__).resolve().parent.parent


def load_board_env(path: Path | None = None) -> dict[str, str]:
    p = path or (ROOT / "config" / "board.env")
    if not p.exists():
        p = ROOT / "config" / "board.env.example"
    out: dict[str, str] = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def load_models(path: Path | None = None) -> dict[str, Any]:
    p = path or (ROOT / "config" / "models.yaml")
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def runnable_models(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    return [m for m in cfg["models"] if m.get("status") == "runnable"]


def deploy_name(model: dict[str, Any]) -> str:
    """Directory name on the board; YAML paths may use the package prefix."""
    return model.get("package_prefix") or model["id"]


def connect(env: dict[str, str], timeout: int = 10) -> paramiko.SSHClient:
    host = env["BOARD_HOST"]
    port = int(env.get("BOARD_PORT", 22))
    user = env.get("BOARD_USER", "root")
    password = env.get("BOARD_PASSWORD") or None
    key_path = env.get("BOARD_KEY") or None
    if not password and not key_path:
        # 尝试默认密钥与 ssh-agent；不猜测用户名或密码
        for candidate in [Path.home() / ".ssh" / "id_ed25519", Path.home() / ".ssh" / "id_rsa"]:
            if candidate.exists():
                key_path = str(candidate)
                break
    sock = socket.create_connection((host, port), timeout=timeout)
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    if password or key_path or (env.get("BOARD_AUTH_METHOD") or "").lower() != "none":
        try:
            client.connect(
                host,
                port=port,
                username=user,
                password=password,
                key_filename=key_path,
                timeout=timeout,
                sock=sock,
                look_for_keys=True,
                allow_agent=True,
            )
            return client
        except paramiko.AuthenticationException:
            if (env.get("BOARD_AUTH_METHOD") or "").lower() == "none":
                pass  # fall through to explicit 'none' auth
            else:
                raise
    # EVK images may allow the SSH "none" auth method (no password/key).
    transport = paramiko.Transport(sock)
    transport.connect()
    transport.auth_none(user)
    client._transport = transport
    return client


def exec_cmd(client: paramiko.SSHClient, cmd: str, timeout: int = 60) -> tuple[int, str, str]:
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode("utf-8", "replace")
    err = stderr.read().decode("utf-8", "replace")
    rc = stdout.channel.recv_exit_status()
    return rc, out, err


def apply_performance_mode(client: "paramiko.SSHClient", models_dir: "Path | None" = None) -> dict:
    """Push and run the official set_performance.sh, then verify governor state.

    The script is platform-agnostic and identical across packages. It is
    idempotent but must be re-applied after each board reboot.
    """
    import zipfile
    import tempfile

    base = models_dir or (ROOT / "models")
    script_content = None
    for zpath in sorted(base.glob("*.zip")):
        with zipfile.ZipFile(zpath) as zf:
            for n in zf.namelist():
                if n.endswith("/scripts/set_performance.sh"):
                    script_content = zf.read(n).decode("utf-8", "replace")
                    break
        if script_content:
            break
    if script_content is None:
        return {"ok": False, "error": "set_performance.sh not found in any package"}

    remote = "/tmp/g720_set_performance.sh"
    sftp = client.open_sftp()
    with sftp.file(remote, "w") as fh:
        fh.write(script_content)
    sftp.close()
    exec_cmd(client, f"chmod +x {remote}")
    rc, out, err = exec_cmd(client, f"sh {remote}", timeout=60)

    governors = {}
    for p in ["/sys/devices/system/cpu/cpufreq/policy0/scaling_governor",
              "/sys/devices/system/cpu/cpufreq/policy6/scaling_governor"]:
        _, g, _ = exec_cmd(client, f"cat {p} 2>/dev/null")
        governors[p] = g.strip()
    thermal = {}
    _, t, _ = exec_cmd(client, "cat /sys/class/thermal/thermal_zone0/mode 2>/dev/null")
    thermal["mode"] = t.strip()
    ok = rc == 0 and all(v == "performance" for v in governors.values() if v)
    return {"ok": ok, "rc": rc, "stdout": out.strip(), "stderr": err.strip(),
            "governors": governors, "thermal": thermal}


def mask_env(env: dict[str, str]) -> dict[str, str]:
    safe = dict(env)
    for k in ("BOARD_PASSWORD", "BOARD_KEY"):
        if safe.get(k):
            safe[k] = "***"
    return safe
