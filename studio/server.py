"""vibe-k12 管线台 —— 本机 Web 服务（FastAPI）。"""
from __future__ import annotations

import mimetypes
import platform
import subprocess
import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel

from . import catalog, config, db

if getattr(sys, "frozen", False):
    UI_FILE = Path(getattr(sys, "_MEIPASS")) / "studio" / "ui" / "index.html"
else:
    UI_FILE = Path(__file__).resolve().parent / "ui" / "index.html"

app = FastAPI(title=config.APP_NAME, version=config.APP_VERSION, docs_url=None, redoc_url=None)

_OVERVIEW_CACHE: dict = {"ts": 0.0, "data": None}
_OVERVIEW_TTL = 8.0
_DETAIL_CACHE: dict[str, tuple[float, dict]] = {}
_DETAIL_TTL = 8.0


def _overview(force: bool = False) -> dict:
    now = time.time()
    if force or _OVERVIEW_CACHE["data"] is None or now - _OVERVIEW_CACHE["ts"] > _OVERVIEW_TTL:
        _OVERVIEW_CACHE["data"] = catalog.build_overview(force=force)
        _OVERVIEW_CACHE["ts"] = now
        _DETAIL_CACHE.clear()
    return _OVERVIEW_CACHE["data"]


def _detail(ep_id: str, force: bool = False) -> dict | None:
    now = time.time()
    cached = _DETAIL_CACHE.get(ep_id)
    if not force and cached and now - cached[0] <= _DETAIL_TTL:
        return cached[1]
    detail = catalog.get_episode_detail(ep_id)
    if detail is not None:
        _DETAIL_CACHE[ep_id] = (now, detail)
    return detail


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    if not UI_FILE.is_file():
        raise HTTPException(status_code=500, detail="UI 文件缺失")
    return HTMLResponse(UI_FILE.read_text(encoding="utf-8"), headers={"Cache-Control": "no-store"})


@app.get("/favicon.ico")
def favicon():
    return HTMLResponse("", status_code=204)


@app.get("/api/health")
def health() -> dict:
    data = _OVERVIEW_CACHE.get("data")
    return {
        "ok": True,
        "service": config.SERVICE_ID,
        "name": config.APP_NAME,
        "version": config.APP_VERSION,
        "repo": str(config.REPO_ROOT),
        "repo_exists": config.REPO_ROOT.is_dir(),
        "episodes": data["stats"]["episodes"] if data else None,
        "generated_at": _OVERVIEW_CACHE.get("ts") or None,
    }


@app.get("/api/overview")
def overview() -> JSONResponse:
    data = _overview()
    return JSONResponse(data, headers={"Cache-Control": "no-store"})


@app.post("/api/refresh")
def refresh() -> JSONResponse:
    data = _overview(force=True)
    return JSONResponse(data, headers={"Cache-Control": "no-store"})


@app.get("/api/episode/{ep_id}")
def episode(ep_id: str) -> JSONResponse:
    detail = _detail(ep_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"未找到期：{ep_id}")
    return JSONResponse(detail, headers={"Cache-Control": "no-store"})


@app.get("/media/{path:path}")
def media(path: str):
    candidate = (config.REPO_ROOT / path).resolve()
    try:
        candidate.relative_to(config.REPO_ROOT)
    except ValueError:
        raise HTTPException(status_code=403, detail="禁止访问仓库外文件")
    if not candidate.is_file():
        raise HTTPException(status_code=404, detail="文件不存在")
    mime, _ = mimetypes.guess_type(candidate.name)
    return FileResponse(candidate, media_type=mime or "application/octet-stream")


class OpenRequest(BaseModel):
    path: str


class UrlRequest(BaseModel):
    url: str


def _allowed_target(target: Path) -> bool:
    roots = [config.REPO_ROOT.resolve(), Path("/Volumes/video/2026")]
    for root in roots:
        try:
            target.relative_to(root)
            return True
        except ValueError:
            continue
    return False


@app.post("/api/open")
def open_path(req: OpenRequest) -> dict:
    target = Path(req.path).expanduser()
    if not target.is_absolute():
        target = config.REPO_ROOT / target
    target = target.resolve()
    if not _allowed_target(target):
        raise HTTPException(status_code=403, detail="只能打开仓库或 NAS 归档目录里的文件")
    if not target.exists():
        raise HTTPException(status_code=404, detail=f"路径不存在：{target}")
    try:
        system = platform.system()
        if system == "Darwin":
            cmd = ["open", "-R", str(target)] if target.is_file() else ["open", str(target)]
        elif system == "Windows":
            cmd = ["explorer", f"/select,{target}"] if target.is_file() else ["explorer", str(target)]
        else:
            cmd = ["xdg-open", str(target.parent if target.is_file() else target)]
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"打开失败：{e}")
    return {"ok": True, "path": str(target)}


@app.post("/api/open-url")
def open_url(req: UrlRequest) -> dict:
    if not req.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="只支持 http(s) 链接")
    try:
        system = platform.system()
        if system == "Darwin":
            subprocess.Popen(["open", req.url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif system == "Windows":
            import os

            os.startfile(req.url)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", req.url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"打开链接失败：{e}")
    return {"ok": True}

# ---------------- 数据库连接配置（MariaDB / vibe_k12） ----------------


class DbConfigIn(BaseModel):
    host: str | None = None
    port: int | None = None
    database: str | None = None
    user: str | None = None
    password: str | None = None
    clear_password: bool = False


@app.get("/api/db/config")
def db_config() -> dict:
    """返回当前生效的连接信息（永不返回密码）。"""
    return db.public_config()


@app.post("/api/db/config")
def db_config_save(req: DbConfigIn) -> dict:
    try:
        return db.save_config(req.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"保存配置失败：{exc}")


@app.post("/api/db/test")
def db_test(req: DbConfigIn | None = None) -> dict:
    """测试连接；可带入尚未保存的表单值，不落盘、不写日志。"""
    return db.test_connection(req.model_dump() if req is not None else None)


@app.get("/api/db/status")
def db_status(probe: bool = False) -> dict:
    return db.status(probe=probe)
