-- ============================================================
-- 「智枢」具身智能机器人任务管理系统  初始化测试数据（模拟数据）
-- ============================================================
USE robot_task;

-- 用户：admin / admin123 ， engineer / eng123
INSERT INTO sys_user (username, password, real_name, role) VALUES
 ('admin',    SHA2('admin123', 256), '系统管理员',   'ADMIN'),
 ('engineer', SHA2('eng123', 256),   '机器人工程师', 'OPERATOR');

-- 机器人设备
INSERT INTO robot (name, model, serial_no, status, battery, position_x, position_y, ip_address, remark) VALUES
 ('小智一号', 'TurtleBot3 Burger', 'TB3-001', 'IDLE',    85.00, 1.200, 3.400, '192.168.1.101', '室内导航实验主力'),
 ('小智二号', 'TurtleBot3 Waffle', 'TB3-002', 'BUSY',    62.50, 2.500, 1.800, '192.168.1.102', '视觉检测实验'),
 ('巡检一号', 'Explorer X500',     'EX-003',  'OFFLINE', 15.00, 0.000, 0.000, '192.168.1.103', '低电量待维护'),
 ('视觉小车', 'VisionBot VB-004',   'VB-004',  'ERROR',   40.00, 4.000, 2.000, '192.168.1.104', '相机驱动异常');

-- 实验项目
INSERT INTO experiment (name, type, owner_id, description, start_date, end_date, status) VALUES
 ('室内自主导航实验', 'NAVIGATION', 2, '基于 Nav2 的室内多点导航实验', '2026-12-01', '2026-12-31', 'RUNNING'),
 ('目标检测实验',     'VISION',     1, '基于 YOLO 的室内物体检测实验', '2026-12-10', '2027-01-10', 'RUNNING'),
 ('多机器人巡检实验', 'INSPECTION', 1, '多机器人协同巡检流程验证',     '2026-11-01', '2026-11-30', 'FINISHED');

-- 机器人任务
INSERT INTO robot_task (name, task_type, robot_id, experiment_id, target_x, target_y, status, priority, created_by, remark) VALUES
 ('从起点到A区导航', 'NAVIGATION', 1, 1, 3.000, 4.000, 'COMPLETED', 1, 2, '到达A区目标点'),
 ('视觉目标识别任务', 'VISION',     1, 2, 0.000, 0.000, 'COMPLETED', 2, 2, '检测室内物体'),
 ('B区巡检任务',     'INSPECTION', 2, 3, 2.500, 1.800, 'COMPLETED', 2, 1, '常规巡检'),
 ('到充电桩导航',     'NAVIGATION', 2, 1, 5.500, 1.000, 'RUNNING',   1, 2, '正在前往充电桩'),
 ('桌面物体检测',     'VISION',     4, 2, 4.000, 2.000, 'PENDING',   2, 1, '等待设备恢复'),
 ('走廊自主导航',     'NAVIGATION', 1, 1, 6.000, 2.500, 'PENDING',   1, 2, '待执行'),
 ('实验台视觉巡检',   'INSPECTION', 3, 3, 1.000, 1.000, 'CANCELLED', 3, 1, '机器人离线取消'),
 ('异常识别测试',     'VISION',     2, 2, 3.000, 2.000, 'FAILED',    2, 2, '路径被遮挡导致失败');

-- 任务执行记录（对应已完成/失败的任务）
INSERT INTO task_record (task_id, start_time, end_time, duration_seconds, result, message) VALUES
 (1, '2026-12-18 10:00:00', '2026-12-18 10:03:20', 200, 'SUCCESS', '导航到达目标点 (3.0, 4.0)'),
 (2, '2026-12-18 10:10:00', '2026-12-18 10:12:10', 130, 'SUCCESS', '检测到 3 个目标'),
 (3, '2026-11-20 09:00:00', '2026-11-20 09:06:00', 360, 'SUCCESS', 'B区巡检完成'),
 (8, '2026-12-19 14:00:00', '2026-12-19 14:01:30',  90, 'FAILED',  '路径规划失败：目标点被遮挡');

-- 视觉检测结果
INSERT INTO detection_result (task_id, image_path, object_class, confidence, bbox_x1, bbox_y1, bbox_x2, bbox_y2, model_version) VALUES
 (2, '/images/detections/chair_01.svg',  'chair',  0.9234, 120, 180, 420, 560, 'yolov8n'),
 (2, '/images/detections/bottle_01.svg', 'bottle', 0.8812, 300, 200, 360, 420, 'yolov8n'),
 (2, '/images/detections/person_01.svg', 'person', 0.9567,  80,  60, 300, 480, 'yolov8n'),
 (5, '/images/detections/laptop_01.svg', 'laptop', 0.9102, 200, 150, 520, 400, 'yolov8s'),
 (8, '/images/detections/box_01.svg',    'box',    0.7640, 260, 220, 480, 460, 'yolov8n');


