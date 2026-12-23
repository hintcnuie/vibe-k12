#!/usr/bin/env python3
"""从当前仓库代码生成 db/02_seed.sql（系列 / 视频 / 资产 / 动画规范 / 发布信息）。

数据源：studio/pipelines.py、studio/animations.py、studio/catalog.py
重新生成：~/miniconda3/envs/vibe12/bin/python tools/gen_db_seed.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio import animations, catalog  # noqa: E402
from studio.pipelines import SERIES, video_code_for  # noqa: E402

OUT = ROOT / "db" / "02_seed.sql"


def q(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v)
    s = s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "")
    return "'" + s + "'"


def jq(obj) -> str:
    return q(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


def asset_row(video_code: str, asset_type: str, variant: str, platform: str | None,
              label: str, file_name: str, file_path: str | None = None,
              nas_path: str | None = None, size_bytes: int | None = None,
              exists: bool = True, is_primary: bool = False) -> str:
    return (
        "INSERT INTO `video_assets` (`video_id`,`asset_type`,`variant`,`platform`,`label`,"
        "`file_name`,`file_path`,`nas_path`,`size_bytes`,`exists_flag`,`is_primary`) "
        f"SELECT `id`,{q(asset_type)},{q(variant)},{q(platform)},{q(label[:120])},"
        f"{q(file_name)},{q(file_path)},{q(nas_path)},{q(size_bytes)},{q(exists)},{q(is_primary)} "
        f"FROM `videos` WHERE `video_code`={q(video_code)} "
        "ON DUPLICATE KEY UPDATE `label`=VALUES(`label`),`file_path`=VALUES(`file_path`),"
        "`nas_path`=VALUES(`nas_path`),`size_bytes`=VALUES(`size_bytes`),"
        "`exists_flag`=VALUES(`exists_flag`),`is_primary`=VALUES(`is_primary`);"
    )


def platform_of(filename: str) -> str | None:
    if "抖音" in filename or "douyin" in filename.lower() or "9x16" in filename or "3x4" in filename:
        return "douyin"
    if "头条" in filename or "toutiao" in filename.lower():
        return "toutiao"
    if "B站" in filename or "bili" in filename.lower():
        return "bilibili"
    return None


def variant_of(filename: str) -> str:
    low = filename.lower()
    if "抖音" in filename or "douyin" in low:
        return "douyin"
    if "头条" in filename or "toutiao" in low:
        return "toutiao"
    if "nosub" in low:
        return "nosub"
    if "cover" in low or "封面" in filename:
        return "cover"
    return "main"


def main() -> None:
    lines: list[str] = []
    add = lines.append
    add("-- =====================================================================")
    add("-- vibe-k12 · 初始数据（由 tools/gen_db_seed.py 生成，请勿手改本文件）")
    add("-- 依赖：先执行 db/01_schema.sql")
    add("-- =====================================================================")
    add("SET NAMES utf8mb4;")
    add("SET time_zone = '+08:00';")
    add("USE `vibe_k12`;\n")

    # ---- series ----
    add("-- 1. 系列")
    for i, s in enumerate(SERIES, 1):
        add(
            "INSERT INTO `series` (`id`,`code`,`name`,`short_name`,`description`,`color`,`pipeline_id`,`nas_dir`,`sort_order`) VALUES ("
            f"{q(s['id'])},{q(s.get('code','S99'))},{q(s['name'])},{q(s.get('short',''))},"
            f"{q(s.get('description') or s.get('desc',''))},{q(s.get('color','#64748b'))},{q(s.get('pipeline','main'))},"
            f"{q(s.get('nas_dir',''))},{i}) "
            "ON DUPLICATE KEY UPDATE `code`=VALUES(`code`),`name`=VALUES(`name`),`short_name`=VALUES(`short_name`),"
            "`description`=VALUES(`description`),`color`=VALUES(`color`),`pipeline_id`=VALUES(`pipeline_id`),"
            "`nas_dir`=VALUES(`nas_dir`),`sort_order`=VALUES(`sort_order`);"
        )
    add("")

    # ---- animation rules ----
    add("-- 2. 全局动画规则")
    for i, r in enumerate(animations.ANIMATION_RULES, 1):
        add(
            "INSERT INTO `animation_rules` (`rule_id`,`title`,`detail`,`sort_order`,`active`) VALUES ("
            f"{q(r['id'])},{q(r['title'])},{q(r['detail'])},{i},1) "
            "ON DUPLICATE KEY UPDATE `title`=VALUES(`title`),`detail`=VALUES(`detail`),"
            "`sort_order`=VALUES(`sort_order`),`active`=1;"
        )
    add("")

    # ---- animation templates ----
    add("-- 3. 模板动画库")
    for key, t in animations.TEMPLATE_ANIMATIONS.items():
        add(
            "INSERT INTO `animation_templates` (`template_key`,`name`,`is_key`,`design_points`,`implementation`,`benchmark_note`) VALUES ("
            f"{q(key)},{q(t['name'])},{q(bool(t.get('key')))},{jq(t.get('design') or [])},"
            f"{q(t.get('implementation',''))},{q(t.get('benchmark_note'))}) "
            "ON DUPLICATE KEY UPDATE `name`=VALUES(`name`),`is_key`=VALUES(`is_key`),"
            "`design_points`=VALUES(`design_points`),`implementation`=VALUES(`implementation`),"
            "`benchmark_note`=VALUES(`benchmark_note`);"
        )
    add("")

    # ---- series rules ----
    add("-- 4. 分系列附加动画规则")
    for sid, rules in animations.SERIES_ANIMATION_RULES.items():
        for idx, text in enumerate(rules, 1):
            add(
                "INSERT INTO `series_animation_rules` (`series_id`,`sort_order`,`rule_text`) VALUES ("
                f"{q(sid)},{idx},{q(text)}) "
                "ON DUPLICATE KEY UPDATE `rule_text`=VALUES(`rule_text`);"
            )
    add("")

    # ---- videos ----
    ov_eps = {e["id"]: e for e in catalog.build_overview().get("episodes", [])}
    add("-- 5. 视频（编号 = 系列编号 + '-' + 唯一 id）")
    for s in SERIES:
        for ep_id in s.get("order") or []:
            d = catalog.get_episode_detail(ep_id)
            code = d.get("code") or video_code_for(ep_id, s["id"])
            status = d.get("status") or "complete"
            if status not in ("draft", "recorded", "complete", "archived"):
                status = "complete"
            bv = ""
            bv_list = d.get("bv") or (ov_eps.get(ep_id) or {}).get("bv") or []
            if isinstance(bv_list, list) and bv_list:
                first = bv_list[0]
                bv = first if isinstance(first, str) else (first.get("bvid") or "")
            pub_url = f"https://www.bilibili.com/video/{bv}" if bv else None
            add(
                "INSERT INTO `videos` (`series_id`,`video_uid`,`video_code`,`title`,`ordinal_label`,`kind`,`pipeline_id`,"
                "`base_uid`,`status`,`width`,`height`,`fps`,`duration_sec`,`scene_count`,`utterance_count`,`char_count`,"
                "`script_path`,`bvid`,`published_url`) VALUES ("
                f"{q(s['id'])},{q(ep_id)},{q(code)},{q(d.get('title') or ep_id)},{q(d.get('ordinal_label') or '')},"
                f"{q(d.get('kind') or 'main')},{q(d.get('pipeline_id') or 'main')},{q(d.get('base_id'))},{q(status)},"
                f"{q(int(d.get('width') or 0))},{q(int(d.get('height') or 0))},{q(int(d.get('fps') or 30))},"
                f"{q(round(float(d.get('duration') or 0), 2))},{q(int(d.get('scenes') or 0))},"
                f"{q(int(d.get('utterance_count') or 0))},{q(int(d.get('chars') or 0))},"
                f"{q(d.get('script_path') or '')},{q(bv or None)},{q(pub_url)}) "
                "ON DUPLICATE KEY UPDATE `series_id`=VALUES(`series_id`),`title`=VALUES(`title`),"
                "`ordinal_label`=VALUES(`ordinal_label`),`kind`=VALUES(`kind`),`pipeline_id`=VALUES(`pipeline_id`),"
                "`base_uid`=VALUES(`base_uid`),`status`=VALUES(`status`),`width`=VALUES(`width`),"
                "`height`=VALUES(`height`),`fps`=VALUES(`fps`),`duration_sec`=VALUES(`duration_sec`),"
                "`scene_count`=VALUES(`scene_count`),`utterance_count`=VALUES(`utterance_count`),"
                "`char_count`=VALUES(`char_count`),`script_path`=VALUES(`script_path`),"
                "`bvid`=VALUES(`bvid`),`published_url`=VALUES(`published_url`);"
            )
    add("")

    # ---- per-episode animation profiles + assets ----
    add("-- 6. 每期动画档案与资产清单")
    for s in SERIES:
        for ep_id in s.get("order") or []:
            d = catalog.get_episode_detail(ep_id)
            code = d.get("code") or video_code_for(ep_id, s["id"])
            add(f"\n-- [{code}] {d.get('title') or ep_id}")
            anim = d.get("animation") or {}
            if anim:
                scenes_json = [
                    {k: sc.get(k) for k in ("index", "template", "label", "name", "key", "design", "implementation", "benchmark_note", "benchmark") if sc.get(k) is not None}
                    for sc in (anim.get("scenes") or [])
                ]
                add(
                    "INSERT INTO `video_animation_profiles` (`video_id`,`rule_id`,`rule_name`,`summary`,`is_benchmark`,"
                    "`benchmark_ref`,`scene_count`,`key_scene_count`,`must_json`,`scenes_json`) "
                    "SELECT `id`,"
                    f"{q(anim.get('rule_id'))},{q(anim.get('rule_name') or '')},{q(anim.get('summary') or '')},"
                    f"{q(bool(anim.get('is_benchmark')))},{q(anim.get('benchmark_ref') or 'dongzhi')},"
                    f"{q(int(anim.get('scene_count') or 0))},{q(int(anim.get('key_scene_count') or 0))},"
                    f"{jq(anim.get('must') or [])},{jq(scenes_json)} "
                    f"FROM `videos` WHERE `video_code`={q(code)} "
                    "ON DUPLICATE KEY UPDATE `rule_id`=VALUES(`rule_id`),`rule_name`=VALUES(`rule_name`),"
                    "`summary`=VALUES(`summary`),`is_benchmark`=VALUES(`is_benchmark`),"
                    "`benchmark_ref`=VALUES(`benchmark_ref`),`scene_count`=VALUES(`scene_count`),"
                    "`key_scene_count`=VALUES(`key_scene_count`),`must_json`=VALUES(`must_json`),"
                    "`scenes_json`=VALUES(`scenes_json`);"
                )

            # 本地文件资产
            files = d.get("files") or {}
            local_seen: set[tuple[str, str, str]] = set()
            for key, f in files.items():
                if not isinstance(f, dict) or not f.get("exists") or not f.get("name") or not f.get("path"):
                    continue
                if key in ("video", "alt_video", "douyin", "toutiao"):
                    atype = "video"
                    variant = variant_of(f["name"]) if key != "video" else "main"
                    plat = platform_of(f["name"])
                    if key == "douyin":
                        variant, plat = "douyin", "douyin"
                    elif key == "toutiao":
                        variant, plat = "toutiao", "toutiao"
                    elif key == "alt_video" and "nosub" in f["name"]:
                        variant = "nosub"
                    primary = key == "video" and variant == "main"
                elif key in ("timeline", "timeline_js"):
                    atype, variant, plat, primary = "timeline", key, None, False
                elif key == "mix":
                    atype, variant, plat, primary = "audio", "mix", None, False
                elif key == "sheet":
                    atype, variant, plat, primary = "sheet", "sheet", None, False
                elif key == "player":
                    atype, variant, plat, primary = "player", "player", None, False
                elif key == "script":
                    atype, variant, plat, primary = "doc", "script", None, False
                else:
                    continue
                fp = ROOT / f["path"]
                size = fp.stat().st_size if fp.exists() else None
                sig = (atype, variant, f["name"])
                if sig in local_seen:
                    continue
                local_seen.add(sig)
                add(asset_row(code, atype, variant, plat, f.get("label") or key, f["name"],
                              f["path"], None, size, True, primary))

            # 本地封面 / 文档
            for c in d.get("covers") or []:
                if not c.get("exists") or not c.get("name"):
                    continue
                plat = platform_of((c.get("label") or "") + " " + c["name"])
                if plat == "douyin" and "bili" in c["name"].lower():
                    plat = "bilibili"
                fp = ROOT / c["path"]
                add(asset_row(code, "cover", c["name"].rsplit(".", 1)[0], plat, c.get("label") or c["name"],
                              c["name"], c["path"], None, fp.stat().st_size if fp.exists() else None, True, False))
            for doc in d.get("docs") or []:
                if not doc.get("exists") or not doc.get("name"):
                    continue
                fp = ROOT / doc["path"]
                add(asset_row(code, "doc", "doc", None, doc.get("label") or doc["name"],
                              doc["name"], doc["path"], None, fp.stat().st_size if fp.exists() else None, True, False))

            # NAS 资产
            nas_seen: set[tuple[str, str, str]] = set()
            for nf in (d.get("nas") or {}).get("files") or []:
                kind = nf.get("kind") or ""
                name = nf.get("name") or ""
                path = nf.get("path") or ""
                if not name or not path:
                    continue
                if kind == "video" or name.lower().endswith(".mp4"):
                    atype = "video"
                    variant = variant_of(name)
                    plat = platform_of(name)
                elif kind in ("cover", "image") or name.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                    atype = "cover"
                    variant = "nas-cover"
                    plat = platform_of(name)
                else:
                    atype, variant, plat = "other", "nas", None
                sig = (atype, variant, name)
                if sig in nas_seen:
                    continue
                nas_seen.add(sig)
                size = nf.get("size_mb")
                size_bytes = int(round(float(size) * 1024 * 1024)) if size is not None else None
                add(asset_row(code, atype, variant, plat, nf.get("kind") or "nas", name,
                              None, path, size_bytes, True, False))

            # 发布记录（当前只种入已知 B 站 BV）
            bv = ""
            bv_list = d.get("bv") or (ov_eps.get(ep_id) or {}).get("bv") or []
            if isinstance(bv_list, list) and bv_list:
                first = bv_list[0]
                bv = first if isinstance(first, str) else (first.get("bvid") or "")
            pub_url = f"https://www.bilibili.com/video/{bv}" if bv else None
            if bv:
                add(
                    "INSERT INTO `video_publications` (`video_id`,`platform`,`title`,`status`,`bvid`,`external_url`,`published_at`) "
                    f"SELECT `id`,'bilibili',{q(d.get('title') or ep_id)},'published',{q(bv)},{q(pub_url)},CURRENT_DATE "
                    f"FROM `videos` WHERE `video_code`={q(code)} "
                    "ON DUPLICATE KEY UPDATE `bvid`=VALUES(`bvid`),`external_url`=VALUES(`external_url`),"
                    "`status`='published';"
                )

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written {OUT} ({OUT.stat().st_size/1024:.1f} KB, {len(lines)} lines)")


if __name__ == "__main__":
    main()
