"""数据库连接配置与连通性检测（MariaDB / vibe_k12）。

配置保存位置：本机数据目录 `db.json`（默认 ~/Library/Application Support/Vibe12 Studio/db.json，
权限 600；可用 VIBE_K12_DB_CONFIG 指定其他路径）。

优先级：环境变量 > 本机 db.json > 默认值。
环境变量（可选，方便桌面端/命令行注入）：
  VIBE_K12_DB_HOST / VIBE_K12_DB_PORT / VIBE_K12_DB_NAME / VIBE_K12_DB_USER / VIBE_K12_DB_PASSWORD

安全约定：配置接口永不回显密码，只返回 password_set；写配置时 password 留空表示保持原密码。
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from . import config

DEFAULTS: dict[str, Any] = {
    "host": "",
    "port": 3306,
    "database": "vibe_k12",
    "user": "vibe_k12_app",
    "password": "",
}
ENV_KEYS = {
    "host": "VIBE_K12_DB_HOST",
    "port": "VIBE_K12_DB_PORT",
    "database": "VIBE_K12_DB_NAME",
    "user": "VIBE_K12_DB_USER",
    "password": "VIBE_K12_DB_PASSWORD",
}
REQUIRED_TABLES = ("series", "videos", "video_assets", "video_animation_profiles")


def config_path() -> Path:
    env = os.getenv("VIBE_K12_DB_CONFIG")
    if env:
        return Path(env).expanduser()
    return config.DATA_DIR / "db.json"


def _coerce_port(value: Any) -> int:
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise ValueError("端口必须是 1–65535 的整数")
    if not (1 <= port <= 65535):
        raise ValueError("端口必须是 1–65535 的整数")
    return port


def read_saved() -> dict[str, Any]:
    path = config_path()
    if not path.is_file():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    out: dict[str, Any] = {}
    for key in DEFAULTS:
        if key in raw and raw[key] is not None:
            out[key] = raw[key]
    if "port" in out:
        try:
            out["port"] = _coerce_port(out["port"])
        except ValueError:
            out.pop("port", None)
    return out


def effective_config() -> tuple[dict[str, Any], list[str]]:
    """合并默认值、db.json 与环境变量，返回 (配置, 被环境变量锁定的字段)。"""
    cfg = dict(DEFAULTS)
    cfg.update(read_saved())
    locked: list[str] = []
    for key, env_name in ENV_KEYS.items():
        val = os.getenv(env_name)
        if val is None or val == "":
            continue
        if key == "port":
            try:
                cfg[key] = _coerce_port(val)
            except ValueError:
                continue
        else:
            cfg[key] = val
        locked.append(key)
    return cfg, locked


def public_config() -> dict[str, Any]:
    cfg, locked = effective_config()
    path = config_path()
    saved = read_saved()
    source = "default"
    if locked:
        source = "env"
    elif saved:
        source = "file"
    configured = bool(cfg.get("host") and cfg.get("user") and cfg.get("database"))
    return {
        "host": str(cfg.get("host") or ""),
        "port": int(cfg.get("port") or 3306),
        "database": str(cfg.get("database") or ""),
        "user": str(cfg.get("user") or ""),
        "password_set": bool(cfg.get("password")),
        "configured": configured,
        "source": source,
        "env_locked": locked,
        "config_file": str(path),
        "config_exists": path.is_file(),
    }


def save_config(payload: dict[str, Any]) -> dict[str, Any]:
    """保存连接信息到本机 db.json。password 缺省或空串 = 沿用已保存密码。"""
    saved = read_saved()
    merged = dict(DEFAULTS)
    merged.update(saved)

    for key in ("host", "database", "user"):
        if key in payload and payload[key] is not None:
            val = str(payload[key]).strip()
            if key == "host" and not val:
                raise ValueError("Host 不能为空（填 NAS 的局域网 IP 或域名）")
            if key == "database" and not val:
                raise ValueError("Database 不能为空（默认 vibe_k12）")
            if key == "user" and not val:
                raise ValueError("User 不能为空（默认 vibe_k12_app）")
            merged[key] = val
    if payload.get("port") is not None:
        merged["port"] = _coerce_port(payload["port"])
    password = payload.get("password")
    if isinstance(password, str) and password != "":
        merged["password"] = password
    if payload.get("clear_password"):
        merged["password"] = ""

    if not merged.get("host"):
        raise ValueError("Host 不能为空（填 NAS 的局域网 IP 或域名）")
    if not merged.get("password"):
        raise ValueError("Password 不能为空（填执行 03_user.sql 时设置的强密码）")

    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return public_config()


def _effective_with_override(payload: dict[str, Any] | None) -> dict[str, Any]:
    """测试连接时可带入尚未保存的表单值；password 留空则沿用已保存/环境变量值。"""
    cfg, _ = effective_config()
    if not payload:
        return cfg
    for key in ("host", "database", "user"):
        val = payload.get(key)
        if val is not None and str(val).strip() != "":
            cfg[key] = str(val).strip()
    if payload.get("port") is not None and str(payload.get("port")).strip() != "":
        cfg["port"] = _coerce_port(payload["port"])
    password = payload.get("password")
    if isinstance(password, str) and password != "":
        cfg["password"] = password
    return cfg


def _friendly_error(exc: Exception, cfg: dict[str, Any]) -> str:
    code = None
    args = getattr(exc, "args", None)
    if args and isinstance(args[0], int):
        code = args[0]
    host = cfg.get("host") or "?"
    port = cfg.get("port") or 3306
    db = cfg.get("database") or "?"
    if code == 1045:
        return "账号或密码不正确（1045）。检查 User / Password 是否与 db/03_user.sql 设置一致。"
    if code == 1049:
        return f"数据库 `{db}` 不存在（1049）。请先在 NAS 执行 db/01_schema.sql。"
    if code == 1044:
        return f"账号 {cfg.get('user')} 无权访问 `{db}`（1044）。检查 GRANT 授权。"
    if code in (2003, 2005, 2013):
        return (
            f"连不上 {host}:{port}（{code}）。确认 Host 是 NAS 局域网 IP、MariaDB 监听 3306、"
            "防火墙放行，且账号 host 授权包含当前 Mac（'%' 或对应网段）。"
        )
    msg = str(exc).replace("\n", " ")[:300]
    return f"连接失败：{msg}"


def test_connection(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """尝试连接并读取基础计数。任何失败都返回 {ok: false, message}，不抛异常。"""
    t0 = time.time()
    try:
        cfg = _effective_with_override(payload)
    except ValueError as exc:
        return {"ok": False, "code": "config", "message": str(exc)}
    if not cfg.get("host") or not cfg.get("user") or not cfg.get("database"):
        return {"ok": False, "code": "config", "message": "请先填写 Host、Database、User。"}
    if not cfg.get("password"):
        return {"ok": False, "code": "config", "message": "请填写 Password（执行 03_user.sql 时设置的强密码）。"}

    try:
        import pymysql
        from pymysql.cursors import DictCursor
    except Exception:
        return {
            "ok": False,
            "code": "driver",
            "message": "缺少 PyMySQL 驱动：请在 vibe12 环境执行 pip install -r requirements-studio.txt。",
        }

    try:
        conn = pymysql.connect(
            host=cfg["host"],
            port=int(cfg["port"]),
            user=cfg["user"],
            password=cfg["password"],
            database=cfg["database"],
            charset="utf8mb4",
            connect_timeout=3,
            read_timeout=5,
            write_timeout=5,
            cursorclass=DictCursor,
        )
    except Exception as exc:  # noqa: BLE001 - 统一转成可读提示
        return {
            "ok": False,
            "code": "connect",
            "message": _friendly_error(exc, cfg),
            "latency_ms": int((time.time() - t0) * 1000),
        }

    try:
        with conn.cursor() as cur:
            cur.execute("SELECT VERSION() AS version, DATABASE() AS db, CURRENT_USER() AS cur_user")
            info = cur.fetchone() or {}
            cur.execute(
                "SELECT COUNT(*) AS n FROM information_schema.tables WHERE table_schema = DATABASE()"
            )
            row = cur.fetchone() or {}
            table_count = int(row.get("n") or 0)
        counts: dict[str, int | None] = {}
        schema_ready = table_count > 0
        if table_count > 0:
            with conn.cursor() as cur:
                for table in REQUIRED_TABLES:
                    try:
                        cur.execute(f"SELECT COUNT(*) AS n FROM `{table}`")
                        counts[table] = int((cur.fetchone() or {}).get("n") or 0)
                    except Exception:  # noqa: BLE001
                        counts[table] = None
                        schema_ready = False
        elapsed = int((time.time() - t0) * 1000)
        if not schema_ready:
            msg = "已连上 MariaDB，但库中没有完整表结构；请先执行 db/01_schema.sql 和 db/02_seed.sql。"
        else:
            msg = (
                f"已连接 {info.get('db') or cfg['database']} · {info.get('version', 'MariaDB')} · "
                f"{counts.get('series', 0)} 个系列 / {counts.get('videos', 0)} 期 / "
                f"{counts.get('video_assets', 0)} 个资产"
            )
        return {
            "ok": True,
            "schema_ready": schema_ready,
            "message": msg,
            "version": info.get("version"),
            "database": info.get("db") or cfg["database"],
            "current_user": info.get("cur_user"),
            "table_count": table_count,
            "counts": counts,
            "latency_ms": elapsed,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "ok": False,
            "code": "query",
            "message": _friendly_error(exc, cfg),
            "latency_ms": int((time.time() - t0) * 1000),
        }
    finally:
        try:
            conn.close()
        except Exception:  # noqa: BLE001
            pass


def status(probe: bool = False) -> dict[str, Any]:
    pub = public_config()
    if probe and pub["configured"]:
        pub["test"] = test_connection(None)
    return pub