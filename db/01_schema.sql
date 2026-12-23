-- =====================================================================
-- vibe-k12 · 视频制作与发布数据库 schema
-- 目标环境：MariaDB 10.11（兼容 MySQL 8.0+ / MariaDB 10.6+）
-- 字符集：utf8mb4 / utf8mb4_unicode_ci（服务器默认 utf8mb3 不影响本库）
-- 执行身份：root@localhost 或具备 CREATE DATABASE / CREATE USER 权限的账号
-- 执行方式：mysql -u root < db/01_schema.sql   （或 phpMyAdmin 导入）
-- 说明：只建库、表、索引与约束；业务数据见 02_seed.sql，应用账号见 03_user.sql
-- =====================================================================

SET NAMES utf8mb4;
SET time_zone = '+08:00';

CREATE DATABASE IF NOT EXISTS `vibe_k12`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `vibe_k12`;

-- ---------------------------------------------------------------------
-- 0. 元信息
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `schema_meta` (
  `meta_key`   VARCHAR(64)  NOT NULL,
  `meta_value` TEXT         NOT NULL,
  `updated_at` DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`meta_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- 1. 系列：S01 AlphaPi / S02 二十四节气 / …
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `series` (
  `id`          VARCHAR(32)  NOT NULL COMMENT '系列内部 id，如 solar',
  `code`        CHAR(3)      NOT NULL COMMENT '系列编号：S01…S99',
  `name`        VARCHAR(80)  NOT NULL,
  `short_name`  VARCHAR(40)  NOT NULL DEFAULT '',
  `description` VARCHAR(500) NOT NULL DEFAULT '',
  `color`       CHAR(7)      NOT NULL DEFAULT '#64748b',
  `pipeline_id` VARCHAR(24)  NOT NULL DEFAULT 'main',
  `nas_dir`     VARCHAR(120) NOT NULL DEFAULT '',
  `sort_order`  TINYINT UNSIGNED NOT NULL DEFAULT 0,
  `created_at`  DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at`  DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_series_code` (`code`),
  CONSTRAINT `chk_series_code` CHECK (`code` >= 'S00' AND `code` <= 'S99')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='视频系列；code 用于拼接视频编号';

-- ---------------------------------------------------------------------
-- 2. 视频：唯一编号 = series.code + '-' + video_uid
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `videos` (
  `id`             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `series_id`      VARCHAR(32)  NOT NULL,
  `video_uid`      VARCHAR(64)  NOT NULL COMMENT '内容唯一 id，如 dongzhi / dongzhi-dy / unit5-weather',
  `video_code`     VARCHAR(80)  NOT NULL COMMENT '视频编号：如 S02-dongzhi（唯一）',
  `title`          VARCHAR(200) NOT NULL,
  `ordinal_label`  VARCHAR(40)  NOT NULL DEFAULT '' COMMENT '第 N 期 / 立冬 / Unit 5 等展示序号',
  `kind`           ENUM('main','english','other') NOT NULL DEFAULT 'main',
  `pipeline_id`    VARCHAR(24)  NOT NULL DEFAULT 'main',
  `base_uid`       VARCHAR(64)  DEFAULT NULL COMMENT '竖版/派生内容指向的母版 uid',
  `status`         ENUM('draft','recorded','complete','archived') NOT NULL DEFAULT 'draft',
  `width`          SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  `height`         SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  `fps`            TINYINT UNSIGNED  NOT NULL DEFAULT 30,
  `duration_sec`   DECIMAL(8,2) DEFAULT NULL,
  `scene_count`    SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  `utterance_count` SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  `char_count`     INT UNSIGNED NOT NULL DEFAULT 0,
  `script_path`    VARCHAR(500) NOT NULL DEFAULT '' COMMENT 'content/<id>.json 或 english/<unit>/dialogue.json',
  `bvid`           VARCHAR(24)  DEFAULT NULL COMMENT 'B 站最新稿件 BV 号',
  `published_url`  VARCHAR(500) DEFAULT NULL,
  `published_at`   DATE         DEFAULT NULL,
  `created_at`     DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at`     DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_videos_code` (`video_code`),
  UNIQUE KEY `uq_videos_series_uid` (`series_id`, `video_uid`),
  KEY `idx_videos_status` (`status`),
  KEY `idx_videos_bvid` (`bvid`),
  CONSTRAINT `fk_videos_series` FOREIGN KEY (`series_id`) REFERENCES `series` (`id`)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT `chk_videos_code` CHECK (`video_code` LIKE 'S__-%')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='每一期视频；video_code 全局唯一';

-- ---------------------------------------------------------------------
-- 3. 资产：成片 / 竖版 / 封面 / 文档 / 时间轴 / NAS 归档文件
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `video_assets` (
  `id`            BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `video_id`      BIGINT UNSIGNED NOT NULL,
  `asset_type`    ENUM('video','cover','doc','audio','timeline','sheet','player','other') NOT NULL,
  `variant`       VARCHAR(48)  NOT NULL DEFAULT 'main' COMMENT 'main / nosub / douyin / toutiao / cover-bili-16x9 …',
  `platform`      ENUM('bilibili','douyin','toutiao','cross') DEFAULT NULL,
  `label`         VARCHAR(120) NOT NULL DEFAULT '',
  `file_name`     VARCHAR(255) NOT NULL,
  `file_path`     VARCHAR(1024) DEFAULT NULL COMMENT '仓库内相对路径，如 out/dongzhi/S02-dongzhi.mp4',
  `nas_path`      VARCHAR(1024) DEFAULT NULL COMMENT 'NAS 绝对路径，如 /Volumes/video/2026/…',
  `size_bytes`    BIGINT UNSIGNED DEFAULT NULL,
  `width`         SMALLINT UNSIGNED DEFAULT NULL,
  `height`        SMALLINT UNSIGNED DEFAULT NULL,
  `duration_sec`  DECIMAL(8,2) DEFAULT NULL,
  `checksum_sha256` CHAR(64) DEFAULT NULL,
  `exists_flag`   TINYINT(1) NOT NULL DEFAULT 1,
  `is_primary`    TINYINT(1) NOT NULL DEFAULT 0,
  `created_at`    DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at`    DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_asset_video_variant_name` (`video_id`, `asset_type`, `variant`, `file_name`),
  KEY `idx_asset_type` (`asset_type`),
  KEY `idx_asset_platform` (`platform`),
  KEY `idx_asset_variant` (`variant`),
  CONSTRAINT `fk_assets_video` FOREIGN KEY (`video_id`) REFERENCES `videos` (`id`)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='每个视频的本地与 NAS 文件清单';

-- ---------------------------------------------------------------------
-- 4. 动画规范：全局规则 / 模板库 / 分系列规则 / 每期档案
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `animation_rules` (
  `rule_id`    VARCHAR(16)  NOT NULL COMMENT 'AR-01 …',
  `title`      VARCHAR(120) NOT NULL,
  `detail`     TEXT         NOT NULL,
  `sort_order` TINYINT UNSIGNED NOT NULL DEFAULT 0,
  `active`     TINYINT(1)   NOT NULL DEFAULT 1,
  `updated_at` DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`rule_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='全系列动画硬规则；对应 studio/animations.py ANIMATION_RULES';

CREATE TABLE IF NOT EXISTS `animation_templates` (
  `template_key`  VARCHAR(40)  NOT NULL COMMENT 'templates/scenes.js 中模板 key',
  `name`          VARCHAR(80)  NOT NULL,
  `is_key`        TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '是否承担知识主动画',
  `design_points` JSON         NOT NULL COMMENT '设计要点数组',
  `implementation` TEXT        NOT NULL COMMENT '代码实现位置与关键变量',
  `benchmark_note` TEXT        NULL COMMENT '用于冬至标杆时的具体参数',
  `updated_at`    DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`template_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='模板动画库；对应 TEMPLATE_ANIMATIONS';

CREATE TABLE IF NOT EXISTS `series_animation_rules` (
  `id`         INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `series_id`  VARCHAR(32)  NOT NULL,
  `sort_order` TINYINT UNSIGNED NOT NULL DEFAULT 0,
  `rule_text`  TEXT         NOT NULL,
  `updated_at` DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_series_rule_order` (`series_id`, `sort_order`),
  CONSTRAINT `fk_series_rules_series` FOREIGN KEY (`series_id`) REFERENCES `series` (`id`)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='分系列附加动画规则';

CREATE TABLE IF NOT EXISTS `video_animation_profiles` (
  `video_id`        BIGINT UNSIGNED NOT NULL,
  `rule_id`         VARCHAR(96)  NOT NULL COMMENT '如 S02-dongzhi-ANIM',
  `rule_name`       VARCHAR(200) NOT NULL,
  `summary`         TEXT         NOT NULL,
  `is_benchmark`    TINYINT(1)   NOT NULL DEFAULT 0,
  `benchmark_ref`   VARCHAR(40)  NOT NULL DEFAULT 'dongzhi',
  `scene_count`     SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  `key_scene_count` SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  `must_json`       JSON         NOT NULL COMMENT '本期必须遵守的动画规则数组',
  `scenes_json`     JSON         NOT NULL COMMENT '逐屏动画设计（模板/标签/设计要点/实现/标杆标记）',
  `updated_at`      DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`video_id`),
  KEY `idx_anim_profile_benchmark` (`is_benchmark`),
  CONSTRAINT `fk_anim_profile_video` FOREIGN KEY (`video_id`) REFERENCES `videos` (`id`)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='每一期的动态动画规则与逐屏设计档案';

-- ---------------------------------------------------------------------
-- 5. 发布信息：B 站 / 抖音 / 头条 标题、封面与状态
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `video_publications` (
  `id`             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `video_id`       BIGINT UNSIGNED NOT NULL,
  `platform`       ENUM('bilibili','douyin','toutiao','other') NOT NULL,
  `title`          VARCHAR(200) NOT NULL DEFAULT '',
  `description`    TEXT         NULL COMMENT '简介 / 文案 / 话题标签',
  `cover_asset_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '指向 video_assets 中选用的封面',
  `status`         ENUM('draft','ready','published','archived') NOT NULL DEFAULT 'draft',
  `bvid`           VARCHAR(24)  DEFAULT NULL,
  `external_url`   VARCHAR(500) DEFAULT NULL,
  `published_at`   DATE         DEFAULT NULL,
  `notes`          TEXT         NULL,
  `created_at`     DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at`     DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_publication_video_platform` (`video_id`, `platform`),
  KEY `idx_publication_status` (`status`),
  KEY `idx_publication_bvid` (`bvid`),
  CONSTRAINT `fk_publication_video` FOREIGN KEY (`video_id`) REFERENCES `videos` (`id`)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT `fk_publication_cover` FOREIGN KEY (`cover_asset_id`) REFERENCES `video_assets` (`id`)
    ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
  COMMENT='按平台记录发布标题/封面/状态与外部链接';

INSERT INTO `schema_meta` (`meta_key`, `meta_value`) VALUES
  ('schema_version', '1.0.0'),
  ('video_code_rule', 'video_code = series.code + "-" + video_uid'),
  ('charset', 'utf8mb4'),
  ('updated_by', 'vibe-k12')
ON DUPLICATE KEY UPDATE `meta_value` = VALUES(`meta_value`);
