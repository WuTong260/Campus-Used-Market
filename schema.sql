-- ==============================================
-- 校园二手物品交易小平台 - 数据库建表脚本
-- ==============================================

-- 如果数据库已存在则删除（可选，生产环境请注释掉）
-- DROP DATABASE IF EXISTS campus_market;
-- CREATE DATABASE campus_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- USE campus_market;

-- ==============================================
-- 1. 用户表 (user)
-- ==============================================
DROP TABLE IF EXISTS `user`;
CREATE TABLE `user` (
    `id`         INT UNSIGNED  NOT NULL AUTO_INCREMENT COMMENT '用户ID（主键）',
    `username`  VARCHAR(50)   NOT NULL COMMENT '用户名',
    `password`   VARCHAR(255) NOT NULL COMMENT '密码（建议加密存储）',
    `student_id` VARCHAR(20)  NOT NULL COMMENT '学号',
    `created_at` TIMESTAMP    DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_username` (`username`),
    UNIQUE KEY `uk_student_id` (`student_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ==============================================
-- 2. 分类表 (category)
-- ==============================================
DROP TABLE IF EXISTS `category`;
CREATE TABLE `category` (
    `id`   INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '分类ID（主键）',
    `name` VARCHAR(50)  NOT NULL COMMENT '分类名称',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品分类表';

-- ==============================================
-- 3. 商品表 (goods)
-- ==============================================
DROP TABLE IF EXISTS `goods`;
CREATE TABLE `goods` (
    `id`           INT UNSIGNED   NOT NULL AUTO_INCREMENT COMMENT '商品ID（主键）',
    `user_id`      INT UNSIGNED   NOT NULL COMMENT '发布人ID（外键关联user表）',
    `name`         VARCHAR(100)   NOT NULL COMMENT '商品名',
    `category_id`  INT UNSIGNED   NOT NULL COMMENT '分类ID（外键关联category表）',
    `price`        DECIMAL(10,2)  NOT NULL COMMENT '价格',
    `content`      TEXT           NULL COMMENT '商品描述',
    `publish_time` TIMESTAMP      DEFAULT CURRENT_TIMESTAMP COMMENT '发布时间',
    `status`       TINYINT        DEFAULT 1 COMMENT '状态：1=在售，0=下架/已售',
    PRIMARY KEY (`id`),
    -- 为外键字段创建索引，加速关联查询
    KEY `idx_user_id` (`user_id`),
    KEY `idx_category_id` (`category_id`),
    -- 为状态字段创建索引，加速"在售"筛选
    KEY `idx_status` (`status`),
    CONSTRAINT `fk_goods_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_goods_category` FOREIGN KEY (`category_id`) REFERENCES `category` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品表';

-- ==============================================
-- 4. 预置分类数据
-- ==============================================
INSERT INTO `category` (`name`) VALUES
    ('书籍'),
    ('数码'),
    ('生活用品'),
    ('运动装备');