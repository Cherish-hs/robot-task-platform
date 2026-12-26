-- ============================================================
-- 「智枢」具身智能机器人任务管理系统  报告要求的 SQL 查询示例
-- ============================================================
USE robot_task;

-- 【多表连接查询 1】任务列表 + 机器人 + 实验 + 创建人（内连接，4 表）
SELECT t.id, t.name, t.task_type, t.status,
       r.name AS robot_name, r.model AS robot_model,
       e.name AS experiment_name, u.real_name AS creator_name,
       t.target_x, t.target_y
FROM robot_task t
JOIN robot r      ON t.robot_id = r.id
JOIN experiment e ON t.experiment_id = e.id
JOIN sys_user u   ON t.created_by = u.id
ORDER BY t.id DESC;

-- 【多表连接查询 2】视觉检测结果 + 任务 + 机器人（左连接，3 表）
SELECT d.id, d.object_class, d.confidence, d.image_path, d.detected_at,
       t.name AS task_name, r.name AS robot_name
FROM detection_result d
LEFT JOIN robot_task t ON d.task_id = t.id
LEFT JOIN robot r      ON t.robot_id = r.id
ORDER BY d.confidence DESC;

-- 【带条件筛选查询 1】按任务类型 + 状态 + 机器人组合筛选（多条件 WHERE）
SELECT id, name, task_type, status, robot_id, priority
FROM robot_task
WHERE task_type = 'NAVIGATION'
  AND status = 'COMPLETED'
  AND robot_id = 1
ORDER BY id DESC;

-- 【带条件筛选查询 2】按检测类别 + 置信度下限 + 时间范围筛选（多条件 WHERE）
SELECT id, task_id, object_class, confidence, detected_at
FROM detection_result
WHERE object_class = 'chair'
  AND confidence >= 0.85
  AND detected_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
ORDER BY detected_at DESC;

-- 【聚合统计查询 1】每台机器人的任务总数与完成数（COUNT / SUM / GROUP BY）
SELECT r.name AS robot_name,
       COUNT(t.id) AS total_tasks,
       SUM(CASE WHEN t.status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_tasks,
       ROUND(SUM(CASE WHEN t.status = 'COMPLETED' THEN 1 ELSE 0 END) / COUNT(t.id) * 100, 1) AS completion_rate
FROM robot r
LEFT JOIN robot_task t ON t.robot_id = r.id
GROUP BY r.id, r.name
ORDER BY total_tasks DESC;

-- 【聚合统计查询 2】按检测类别统计数量与平均置信度（COUNT / AVG / GROUP BY）
SELECT object_class,
       COUNT(*) AS detect_count,
       ROUND(AVG(confidence), 4) AS avg_confidence
FROM detection_result
GROUP BY object_class
ORDER BY detect_count DESC;

-- 【聚合统计查询 3】按任务状态统计数量
SELECT status, COUNT(*) AS task_count
FROM robot_task
GROUP BY status
ORDER BY task_count DESC;
