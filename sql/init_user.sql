-- 创建项目专用数据库账号（应用连接用）
-- 由具有管理员权限的 MySQL 账号执行，例如：sudo mysql < sql/init_user.sql
USE robot_task;

CREATE USER IF NOT EXISTS 'robot'@'localhost' IDENTIFIED BY 'robot123';
GRANT SELECT, INSERT, UPDATE, DELETE ON robot_task.* TO 'robot'@'localhost';
FLUSH PRIVILEGES;
