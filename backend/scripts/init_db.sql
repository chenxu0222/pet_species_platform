-- 猫狗识别 + 宠物店展示平台 · 建表脚本
-- 执行：mysql -u root -p < init_db.sql

CREATE DATABASE IF NOT EXISTS `pet_species` DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `pet_species`;

-- ============ 用户表 ============
CREATE TABLE IF NOT EXISTS `user` (
  `id`          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `openid`      VARCHAR(64)  NOT NULL COMMENT '微信 openid',
  `nickname`    VARCHAR(60)  DEFAULT '',
  `avatar_url`  VARCHAR(500) DEFAULT '',
  `created_at`  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_openid` (`openid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ============ 物种主表 ============
CREATE TABLE IF NOT EXISTS `species` (
  `id`              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `species_name`    VARCHAR(100) NOT NULL COMMENT '物种名，如：英国短毛猫',
  `category`        TINYINT      NOT NULL COMMENT '1=猫 2=狗',
  `alias`           VARCHAR(255) DEFAULT '' COMMENT '别名，逗号分隔',
  `appearance_desc` TEXT         NOT NULL COMMENT '外貌描述（RAG 核心文本）',
  `characteristics` TEXT         NOT NULL COMMENT '性格特点',
  `habits`          TEXT         NOT NULL COMMENT '生活习性',
  `suitable_owner`  TEXT         NOT NULL COMMENT '适合人群',
  `care_tips`       TEXT         COMMENT '饲养注意事项',
  `image_url`       VARCHAR(500) COMMENT '代表图',
  `status`          TINYINT      NOT NULL DEFAULT 1 COMMENT '1=启用 0=停用',
  `created_at`      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at`      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY `idx_category` (`category`),
  KEY `idx_name` (`species_name`),
  FULLTEXT KEY `ft_alias` (`alias`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物物种表';

-- ============ 物种图片表 ============
CREATE TABLE IF NOT EXISTS `species_images` (
  `id`         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `species_id` BIGINT UNSIGNED NOT NULL,
  `image_url`  VARCHAR(500) NOT NULL,
  `image_desc` VARCHAR(255) DEFAULT '',
  `is_cover`   TINYINT NOT NULL DEFAULT 0,
  `sort_order` INT NOT NULL DEFAULT 0,
  KEY `idx_species` (`species_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='物种图片';

-- ============ 宠物店表 ============
CREATE TABLE IF NOT EXISTS `pet_store` (
  `id`             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `name`           VARCHAR(120) NOT NULL,
  `address`        VARCHAR(255) NOT NULL,
  `longitude`      DECIMAL(10,7) NOT NULL,
  `latitude`       DECIMAL(10,7) NOT NULL,
  `phone`          VARCHAR(20)  DEFAULT '',
  `rating`         DECIMAL(2,1) DEFAULT 5.0,
  `business_hours` VARCHAR(120) DEFAULT '',
  `cover_url`      VARCHAR(500) DEFAULT '',
  `intro`          TEXT COMMENT '店铺简介',
  `status`         TINYINT NOT NULL DEFAULT 1,
  `created_at`     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_geo` (`longitude`, `latitude`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物店表（人工录入，仅展示）';

-- ============ 店铺宠物表 ============
CREATE TABLE IF NOT EXISTS `store_pets` (
  `id`            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `store_id`      BIGINT UNSIGNED NOT NULL,
  `species_id`    BIGINT UNSIGNED COMMENT '关联物种，可为空',
  `pet_name`      VARCHAR(60)  DEFAULT '',
  `age`           VARCHAR(30)  DEFAULT '',
  `gender`        TINYINT      COMMENT '1=公 2=母',
  `price`         DECIMAL(10,2) DEFAULT 0,
  `image_urls`    JSON         COMMENT '多张图片 URL 数组',
  `owner_comment` TEXT         COMMENT '店主评价',
  `status`        TINYINT NOT NULL DEFAULT 1 COMMENT '1=在售 0=已售',
  `created_at`    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_store` (`store_id`),
  KEY `idx_species` (`species_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='店铺在售宠物表';

-- ============ RAG 分块表（向量本体存 RedisSearch） ============
CREATE TABLE IF NOT EXISTS `rag_chunks` (
  `id`           BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `species_id`   BIGINT UNSIGNED NOT NULL,
  `chunk_type`   VARCHAR(30)  NOT NULL COMMENT 'appearance/characteristics/habits/suitable_owner/care',
  `chunk_text`   TEXT         NOT NULL COMMENT '向量化的原文',
  `redis_key`    VARCHAR(100) COMMENT 'RedisSearch 中对应的 doc key',
  `chunk_index`  INT NOT NULL DEFAULT 0,
  `created_at`   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_species` (`species_id`),
  UNIQUE KEY `uk_redis_key` (`redis_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='RAG 分块底账';

-- ============ 收藏表 ============
CREATE TABLE IF NOT EXISTS `favorite` (
  `id`          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `user_id`     BIGINT UNSIGNED NOT NULL,
  `target_type` TINYINT NOT NULL COMMENT '1=物种 2=店铺宠物',
  `target_id`   BIGINT UNSIGNED NOT NULL,
  `created_at`  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_fav` (`user_id`, `target_type`, `target_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='收藏';

-- ============ 识别日志 ============
CREATE TABLE IF NOT EXISTS `recognition_log` (
  `id`                 BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `user_id`            BIGINT UNSIGNED DEFAULT 0,
  `image_url`          VARCHAR(500) NOT NULL,
  `image_md5`          CHAR(32)     NOT NULL,
  `recognized_species` VARCHAR(100),
  `confidence`         DECIMAL(5,4),
  `rag_ids`            JSON,
  `cost_ms`            INT DEFAULT 0,
  `created_at`         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `idx_md5` (`image_md5`),
  KEY `idx_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='图片识别日志';
