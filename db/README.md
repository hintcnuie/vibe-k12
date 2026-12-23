# 数据库（MariaDB 10.11）

本目录保存 vibe-k12 视频台账库的建表与种子脚本，全部可手工执行；脚本幂等，可重复导入。



| 文件              | 作用                                             | 执行身份                          |
| --------------- | ---------------------------------------------- | ----------------------------- |
| `01_schema.sql` | 建库 `vibe_k12`（utf8mb4）与 9 张表、索引、外键、CHECK 约束    | `root@localhost` 或有 DDL 权限的账号 |
| `02_seed.sql`   | 写入 6 个系列、23 期视频、编号、资产清单、动画规则 / 模板 / 每期档案、已知 BV | 同 `01_schema.sql`             |
| `03_user.sql`   | 创建独立账号 `vibe_k12_app` 并只授 DML 权限               | `root@localhost`              |

## 执行顺序（NAS 上 MariaDB 10.11.11）

> 目标库建于 NAS 的 MariaDB，不影响服务器默认 
>
> `utf8mb3`
>
> ；本库统一 
>
> `utf8mb4_unicode_ci`
>
> 。



1. **先改密码**：编辑 `db/03_user.sql`，把两处 `CHANGE_ME_BEFORE_EXECUTE` 换成强密码（至少 16 位）。

2. 用 `root@localhost` 通过 SSH（UNIX socket）或 phpMyAdmin 的 SQL 导入，按顺序执行：



```
mysql -u root < db/01_schema.sql
mysql -u root < db/02_seed.sql
mysql -u root < db/03_user.sql
```

phpMyAdmin 里则分别选中 `vibe_k12`（第一步会创建）后，在「导入」页依次上传执行三个文件；`02_seed.sql` 约 400 KB，注意 `upload_max_filesize`/`post_max_size` 若小于 1 MB 需改用 SSH `mysql` 命令。



1. 验证：



```
USE vibe_k12;
SELECT COUNT(*) AS series FROM series;     -- 6
SELECT COUNT(*) AS videos FROM videos;     -- 23
SELECT video_code, title FROM videos ORDER BY series_id, id;
SELECT video_code, is_benchmark, key_scene_count FROM videos
  JOIN video_animation_profiles p ON p.video_id = videos.id
  WHERE is_benchmark = 1;                  -- S02-dongzhi / S02-dongzhi-dy
SHOW GRANTS FOR 'vibe_k12_app'@'%';
```



1. Mac 端应用连接参数（示例，密码为上一步设置的值）：



| 项        | 值              |
| -------- | -------------- |
| Host     | NAS 的局域网 IP    |
| Port     | `3306`         |
| Database | `vibe_k12`     |
| User     | `vibe_k12_app` |
| Password | 你自己设置的强密码      |

## 在管线台应用里配置连接

管线台（Web、桌面窗口与 DMG 安装版）侧栏底部已内置 **数据库** 卡片，不需要改代码或仓库文件：

1. 打开管线台，点左下角「配置连接」。
2. 按下表填写：Host 填 NAS 的局域网 IP（例如 `192.168.50.10`）、Port `3306`、Database `vibe_k12`、User `vibe_k12_app`、Password 填执行 `03_user.sql` 时设置的强密码。
3. 先点「测试连接」——成功会显示 MariaDB 版本与 `系列 / 期 / 资产` 数量；失败会给出具体原因（密码错、库不存在、NAS 不可达等）。
4. 点「保存」写入本机 `~/Library/Application Support/Vibe12 Studio/db.json`（权限 600，密码不回显、不进 Git）；下次启动会自动探测连接，侧栏显示「数据库已连接」。

不用界面时也可以用环境变量覆盖（优先级：环境变量 > `db.json` > 默认值）：

```bash
export VIBE_K12_DB_HOST=192.168.50.10
export VIBE_K12_DB_PORT=3306
export VIBE_K12_DB_NAME=vibe_k12
export VIBE_K12_DB_USER=vibe_k12_app
export VIBE_K12_DB_PASSWORD='你的强密码'
```

> 安全提醒：`db/03_user.sql` 是入库脚本，仓库里应保持占位符 `CHANGE_ME_BEFORE_EXECUTE`。如果你已在工作区把它改成真实密码，执行完请还原，不要把真实密码提交或推送到 GitHub。

## 表结构速览



* `series`：系列编号 `S01…S06`（`code` 全局唯一，正则 `^S\d{2}$`）。

* `videos`：`video_uid` + `video_code`（= `series.code + '-' + video_uid`，唯一约束 + 正则校验），记录标题、时长、分辨率、场景 / 句数 / 字数、剧本路径、最新 B 站 BV。

* `video_assets`：本地与 NAS 的成片 / 竖版 / 封面 / 文档 / 时间轴 / 音轨等清单，区分 `variant` 与 `platform`。

* `animation_rules` / `animation_templates` / `series_animation_rules` / `video_animation_profiles`：与 `studio/animations.py` 同步的全局规则、模板设计要点、分系列规则与每期逐屏动画档案；冬至两期 `is_benchmark=1`。

* `video_publications`：按平台记录发布标题、文案、所选封面（外键到 `video_assets`）、状态、BV / 链接与日期。

* `schema_meta`：schema 版本与编号规则说明。

## 重新生成种子

仓库代码更新后（新增期、修改动画规则 / 模板），运行：



```
~/miniconda3/envs/vibe12/bin/python tools/gen_db_seed.py
```

会从 `studio/pipelines.py`、`studio/animations.py`、`studio/catalog.py` 重新生成 `db/02_seed.sql`，再重复执行第 2 步即可幂等更新。

## 说明与边界



* 应用账号只授 `SELECT, INSERT, UPDATE, DELETE`，不含 DDL；后续迁移表结构仍用 root 执行新 SQL。

* `03_user.sql` 同时建 `'vibe_k12_app'@'localhost'` 与 `'@'%'`；如只允许固定网段，把 `'%'` 改为 `'192.168.%'` 后执行。

* NAS 上不属于 6 个系列的旧视频（`学习方法`、5 个 AI 编程目录、`劝学`）尚未纳入 `videos`，未来如需管理，分配新系列编号（如 `S07`）后重新生成种子。