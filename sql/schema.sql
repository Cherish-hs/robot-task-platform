-- ============================================================
-- 「智枢」具身智能机器人任务管理系统  建表脚本
-- MySQL 8.0
-- ============================================================
DROP DATABASE IF EXISTS robot_task;
CREATE DATABASE robot_task DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE robot_task;

-- 1. 系统用户表（管理员 / 机器人工程师）
CREATE TABLE sys_user (
    id          BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    username    VARCHAR(50)  NOT NULL COMMENT '用户名',
    password    VARCHAR(64)  NOT NULL COMMENT '密码SHA-256',
    real_name   VARCHAR(50)  NOT NULL COMMENT '真实姓名',
    role        VARCHAR(20)  NOT NULL COMMENT '角色:ADMIN/OPERATOR',
    status      TINYINT      NOT NULL DEFAULT 1 COMMENT '1启用 0禁用',
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_user_username (username),
    CONSTRAINT ck_user_role CHECK (role IN ('ADMIN', 'OPERATOR'))
) COMMENT '系统用户';

-- 2. 机器人设备表
CREATE TABLE robot (
    id           BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    name         VARCHAR(50)  NOT NULL COMMENT '机器人名称',
    model        VARCHAR(50)  NOT NULL COMMENT '型号',
    serial_no    VARCHAR(50)  NOT NULL COMMENT '序列号',
    status       VARCHAR(20)  NOT NULL DEFAULT 'OFFLINE' COMMENT 'IDLE/BUSY/OFFLINE/ERROR',
    battery      DECIMAL(5,2) NOT NULL DEFAULT 100.00 COMMENT '电量%',
    position_x   DECIMAL(10,3) NOT NULL DEFAULT 0 COMMENT '当前X坐标(m)',
    position_y   DECIMAL(10,3) NOT NULL DEFAULT 0 COMMENT '当前Y坐标(m)',
    ip_address   VARCHAR(45)           DEFAULT NULL COMMENT '接入IP(预留ROS2)',
    remark       VARCHAR(200)          DEFAULT NULL COMMENT '备注',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_robot_serial (serial_no),
    KEY idx_robot_status (status),
    CONSTRAINT ck_robot_status CHECK (status IN ('IDLE', 'BUSY', 'OFFLINE', 'ERROR')),
    CONSTRAINT ck_robot_battery CHECK (battery >= 0 AND battery <= 100)
) COMMENT '机器人设备';

-- 3. 实验项目表
CREATE TABLE experiment (
    id           BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    name         VARCHAR(100) NOT NULL COMMENT '实验名称',
    type         VARCHAR(30)  NOT NULL COMMENT '实验类型',
    owner_id     BIGINT       NOT NULL COMMENT '负责人',
    description  VARCHAR(500)          DEFAULT NULL COMMENT '实验描述',
    start_date   DATE         NOT NULL COMMENT '开始日期',
    end_date     DATE         NOT NULL COMMENT '结束日期',
    status       VARCHAR(20)  NOT NULL DEFAULT 'PLANNING' COMMENT 'PLANNING/RUNNING/FINISHED',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (id),
    KEY idx_exp_owner (owner_id),
    CONSTRAINT fk_exp_owner FOREIGN KEY (owner_id) REFERENCES sys_user (id),
    CONSTRAINT ck_exp_status CHECK (status IN ('PLANNING', 'RUNNING', 'FINISHED')),
    CONSTRAINT ck_exp_date CHECK (end_date >= start_date)
) COMMENT '实验项目';

-- 4. 机器人任务表
CREATE TABLE robot_task (
    id             BIGINT        NOT NULL AUTO_INCREMENT COMMENT '主键',
    name           VARCHAR(100)  NOT NULL COMMENT '任务名称',
    task_type      VARCHAR(30)   NOT NULL COMMENT 'NAVIGATION/INSPECTION/VISION/OTHER',
    robot_id       BIGINT        NOT NULL COMMENT '执行机器人',
    experiment_id  BIGINT        NOT NULL COMMENT '所属实验',
    target_x       DECIMAL(10,3)          DEFAULT NULL COMMENT '目标X坐标',
    target_y       DECIMAL(10,3)          DEFAULT NULL COMMENT '目标Y坐标',
    status         VARCHAR(20)   NOT NULL DEFAULT 'PENDING' COMMENT 'PENDING/RUNNING/COMPLETED/FAILED/CANCELLED',
    priority       TINYINT       NOT NULL DEFAULT 2 COMMENT '优先级:1高 2中 3低',
    created_by     BIGINT        NOT NULL COMMENT '创建人',
    created_at     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    remark         VARCHAR(200)           DEFAULT NULL COMMENT '备注',
    PRIMARY KEY (id),
    KEY idx_task_robot (robot_id),
    KEY idx_task_exp (experiment_id),
    KEY idx_task_status (status),
    KEY idx_task_type (task_type),
    CONSTRAINT fk_task_robot FOREIGN KEY (robot_id) REFERENCES robot (id),
    CONSTRAINT fk_task_exp   FOREIGN KEY (experiment_id) REFERENCES experiment (id),
    CONSTRAINT fk_task_user  FOREIGN KEY (created_by) REFERENCES sys_user (id),
    CONSTRAINT ck_task_type CHECK (task_type IN ('NAVIGATION', 'INSPECTION', 'VISION', 'OTHER')),
    CONSTRAINT ck_task_status CHECK (status IN ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED')),
    CONSTRAINT ck_task_priority CHECK (priority IN (1, 2, 3))
) COMMENT '机器人任务';

-- 5. 任务执行记录表
CREATE TABLE task_record (
    id                BIGINT        NOT NULL AUTO_INCREMENT COMMENT '主键',
    task_id           BIGINT        NOT NULL COMMENT '所属任务',
    start_time        DATETIME      NOT NULL COMMENT '开始时间',
    end_time          DATETIME      NOT NULL COMMENT '结束时间',
    duration_seconds  INT           NOT NULL DEFAULT 0 COMMENT '耗时(秒)',
    result            VARCHAR(20)   NOT NULL COMMENT 'SUCCESS/FAILED/PARTIAL',
    message           VARCHAR(500)           DEFAULT NULL COMMENT '执行说明/失败原因',
    created_at        DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (id),
    KEY idx_record_task (task_id),
    KEY idx_record_result (result),
    CONSTRAINT fk_record_task FOREIGN KEY (task_id) REFERENCES robot_task (id),
    CONSTRAINT ck_record_result CHECK (result IN ('SUCCESS', 'FAILED', 'PARTIAL'))
) COMMENT '任务执行记录';

-- 6. 视觉检测结果表
CREATE TABLE detection_result (
    id             BIGINT        NOT NULL AUTO_INCREMENT COMMENT '主键',
    task_id        BIGINT        NOT NULL COMMENT '所属任务',
    image_path     VARCHAR(255)  NOT NULL COMMENT '检测图片路径',
    object_class   VARCHAR(50)   NOT NULL COMMENT '检测类别',
    confidence     DECIMAL(5,4)  NOT NULL COMMENT '置信度0-1',
    bbox_x1        INT                    DEFAULT NULL COMMENT '检测框左上X',
    bbox_y1        INT                    DEFAULT NULL COMMENT '检测框左上Y',
    bbox_x2        INT                    DEFAULT NULL COMMENT '检测框右下X',
    bbox_y2        INT                    DEFAULT NULL COMMENT '检测框右下Y',
    model_version  VARCHAR(30)   NOT NULL DEFAULT 'yolov8n' COMMENT '模型版本',
    detected_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
    PRIMARY KEY (id),
    KEY idx_det_task (task_id),
    KEY idx_det_class (object_class),
    CONSTRAINT fk_det_task FOREIGN KEY (task_id) REFERENCES robot_task (id),
    CONSTRAINT ck_det_conf CHECK (confidence >= 0 AND confidence <= 1)
) COMMENT '视觉检测结果';
