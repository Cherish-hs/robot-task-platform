# 「智枢」具身智能机器人任务管理系统

> 项目综合实训 2 · 数据库与网页前后端小型 Web 应用

**技术栈**：Python 3.12 + Flask 3 + PyMySQL + MySQL 8.0 + Vue 3 + Vite + Element Plus + Axios

---

## 一、项目简介

面向具身智能机器人的**实验与任务管理平台**：统一管理机器人设备、实验项目、机器人任务、任务执行记录和视觉检测结果。
本次实训只做 Web + 数据库，不接真实机器人；表结构已为后续 ROS2 / Nav2 / YOLO 接入预留位置、电量、IP、目标点等字段。

## 二、目录结构

```
robot-task-platform/
├── sql/
│   ├── schema.sql      # 建库建表脚本（6 张表，6 个外键）
│   ├── data.sql        # 初始化测试数据（模拟数据）
│   ├── init_user.sql   # 创建应用数据库账号 robot/robot123
│   └── queries.sql     # 报告要求的 SQL 查询示例
├── backend-py/         # Python Flask 后端（端口 8080，当前使用）
│   ├── app.py          # 路由 + 鉴权 + 全部接口
│   ├── db.py           # PyMySQL 连接与查询封装
│   └── requirements.txt
├── frontend/           # Vue 3 前端（端口 5173）
│   ├── package.json
│   ├── public/images/detections/   # 检测示例图片
│   └── src/...
└── report/
    ├── ER图.png
    ├── 功能结构图.png
    └── 实训报告草稿.md
```

## 三、快速开始

### 1. 初始化数据库（需 MySQL 管理员权限，如 sudo mysql）

```bash
cd robot-task-platform
sudo mysql < sql/schema.sql
sudo mysql robot_task < sql/data.sql
sudo mysql < sql/init_user.sql
```

> `schema.sql` 会先 `DROP DATABASE IF EXISTS robot_task` 再重建，谨慎在有数据的环境执行。

### 2. 启动后端（Python Flask）

```bash
cd backend-py
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
./.venv/bin/python app.py
```

- 默认连接 `localhost:3306/robot_task`，账号 `robot / robot123`（在 `db.py` 中配置）
- 启动后地址：<http://localhost:8080>
- 若想用 Java 版后端：`cd backend && mvn spring-boot:run`（接口一致，前端无需改动）

> 注意：8080 端口同一时间只能被一个后端占用。

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

- 访问：<http://localhost:5173>
- Vite 已配置 `/api` 代理到 `http://localhost:8080`

### 4. 默认账号

| 角色 | 用户名 | 密码 | 可见功能 |
|---|---|---|---|
| 管理员 ADMIN | `admin` | `admin123` | 全部功能 |
| 机器人工程师 OPERATOR | `engineer` | `eng123` | 数据概览、机器人任务、执行记录、视觉检测结果 |

## 四、功能清单

| 模块 | 功能 | 角色 |
|---|---|---|
| 登录 | 登录 / 退出 / 角色菜单 | 全部 |
| 数据概览 | 机器人状态统计、任务完成率、任务状态分布、检测类别统计 | 全部 |
| 机器人设备管理 | 按状态/关键字筛选、新增、编辑、删除 | 管理员 |
| 实验项目管理 | 按状态/关键字筛选、新增、编辑、删除、负责人 | 管理员 |
| 机器人任务管理 | 按机器人/实验/类型/状态筛选、新建、编辑、删除、目标点、优先级 | 全部 |
| 执行记录管理 | 录入、编辑、删除、按任务/结果筛选；录入结果自动同步任务状态 | 全部 |
| 视觉检测结果管理 | 图片预览、按类别/置信度/任务筛选、增删改 | 全部 |

## 五、报告指标对照

| 报告要求 | 项目落实 |
|---|---|
| ≥3 张相互关联数据表、≥2 个外键 | 6 张表、6 个外键 |
| 主键、外键、非空、唯一、默认值、CHECK | 均已设置 |
| 字段类型合理 | 使用 BIGINT/VARCHAR/INT/DECIMAL/DATE/DATETIME/TINYINT，无全 varchar |
| 页面 ≥3 个 + 完整业务闭环 | 登录→任务新建→查询→编辑→录入执行记录→删除；机器人、实验、检测等 CRUD 齐全 |
| ≥2 个可交互表单 + 表单校验 | 登录、机器人、实验、任务、执行记录、检测结果等表单均有必填校验 |
| ≥5 个功能点、≥3 个业务实体 | 7 个功能模块；机器人、实验、任务、执行记录、检测结果、用户等实体 |
| ≥2 类角色且权限不同 | ADMIN / OPERATOR，前端菜单 + 后端接口双重控制 |
| 增删改查 | 机器人、实验、任务、执行记录、视觉检测结果均提供增加、查询、编辑、删除 |
| 2 个多表连接查询 | `sql/queries.sql`：任务 4 表连接、检测结果 3 表左连接；后端 `listTasks` / `listDetections` 实现 |
| 2 个多条件 WHERE 查询 | `sql/queries.sql`：任务类型+状态+机器人、检测类别+置信度+时间；后端筛选接口多条件组合 |
| 1 个聚合统计查询 | 各机器人任务数与完成率、检测类别计数与平均置信度、任务状态分布 |
| 禁止无 WHERE 的更新/删除 | 所有 UPDATE/DELETE 均按主键或明确条件执行 |

## 六、核心设计亮点

1. **任务执行记录事务联动**：`addRecord` 用 `@Transactional`，插入记录后用 `TIMESTAMPDIFF` 计算耗时，并同步将任务状态更新为 COMPLETED / FAILED。
2. **外键保护**：删除机器人、实验、任务前先检查是否被引用，给出友好提示而不是数据库报错。
3. **筛选与分页**：后端动态 SQL（`WHERE 1=1` + 参数化 `?`）防止 SQL 注入，支持多条件组合与分页。
4. **角色权限**：登录签发内存 Token，拦截器校验；管理员专用接口由后端 `requireAdmin` 再次校验。
5. **为后续扩展预留**：`robot.position_x/y/battery/ip_address`、`robot_task.target_x/y`、`robot_task.task_type` 可直接接入 ROS2 / Nav2 / YOLO。
