import hashlib
import uuid
from datetime import date, datetime
from decimal import Decimal

from flask import Flask, g, jsonify, request
from werkzeug.exceptions import HTTPException

from db import exec_sql, get_conn, query_all, query_one

app = Flask(__name__)


# ==================== JSON 序列化支持 Decimal / 日期 ====================
def _json_default(o):
    if isinstance(o, Decimal):
        return float(o)
    if isinstance(o, (datetime, date)):
        return o.isoformat()
    raise TypeError(f"无法序列化类型: {type(o)}")


app.json.default = _json_default
app.json.ensure_ascii = False  # 让中文直接输出，便于阅读


class BizError(Exception):
    pass


# ==================== 工具函数 ====================
def s(o):
    return None if o is None else str(o).strip()


def s0(o):
    """字符串，None 转空串"""
    return "" if o is None else str(o).strip()


def to_int(o):
    if o is None or str(o).strip() == "":
        return None
    return int(o)


def to_dec(o):
    if o is None or str(o).strip() == "":
        return None
    return Decimal(str(o))


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ==================== 登录态与鉴权 ====================
TOKENS = {}


@app.before_request
def auth_check():
    if request.method == "OPTIONS":
        return None
    if not request.path.startswith("/api/"):
        return None
    if request.path == "/api/auth/login":
        return None
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else auth
    user = TOKENS.get(token)
    if not user:
        return jsonify(code=401, message="未登录或登录已过期"), 401
    g.user = user
    g.token = token
    return None


@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET,POST,PUT,DELETE,OPTIONS"
    return resp


def require_admin():
    if g.user.get("role") != "ADMIN":
        raise BizError("无权限：该操作仅管理员可用")


# ==================== 错误处理 ====================
@app.errorhandler(BizError)
def handle_biz(e):
    return jsonify(code=400, message=str(e))


@app.errorhandler(Exception)
def handle_error(e):
    if isinstance(e, HTTPException):
        return jsonify(code=e.code, message=e.description), e.code
    import traceback
    traceback.print_exc()
    return jsonify(code=500, message="服务器内部错误：" + str(e))


# ==================== 登录 ====================
@app.post("/api/auth/login")
def login():
    body = request.get_json(silent=True) or {}
    username = s0(body.get("username"))
    password = s0(body.get("password"))
    if not username or not password:
        raise BizError("用户名和密码不能为空")
    user = query_one(
        "SELECT id, username, real_name AS realName, role, status "
        "FROM sys_user WHERE username=%s AND password=%s",
        (username, sha256(password)),
    )
    if not user:
        raise BizError("用户名或密码错误")
    if int(user["status"]) != 1:
        raise BizError("账号已禁用")
    token = uuid.uuid4().hex
    user_info = {
        "userId": user["id"],
        "username": username,
        "realName": user["realName"],
        "role": user["role"],
    }
    TOKENS[token] = user_info
    return jsonify({"token": token, **user_info})


@app.post("/api/auth/logout")
def logout():
    TOKENS.pop(g.token, None)
    return jsonify(success=True)


@app.get("/api/auth/me")
def me():
    return jsonify(
        userId=g.user["userId"], username=g.user["username"], role=g.user["role"]
    )


@app.get("/api/auth/users")
def users():
    return jsonify(
        query_all(
            "SELECT id, username, real_name AS realName, role "
            "FROM sys_user WHERE status = 1 ORDER BY id"
        )
    )


# ==================== 机器人 ====================
@app.get("/api/robots")
def list_robots():
    status = request.args.get("status")
    model = request.args.get("model")
    keyword = request.args.get("keyword")
    sql = (
        "SELECT id, name, model, serial_no AS serialNo, status, battery, "
        "position_x AS positionX, position_y AS positionY, ip_address AS ipAddress, "
        "remark, created_at AS createdAt FROM robot WHERE 1=1"
    )
    args = []
    if status:
        sql += " AND status=%s"
        args.append(status)
    if model:
        sql += " AND model LIKE %s"
        args.append("%" + model + "%")
    if keyword:
        sql += " AND (name LIKE %s OR serial_no LIKE %s)"
        args += ["%" + keyword + "%"] * 2
    sql += " ORDER BY id"
    return jsonify(query_all(sql, tuple(args)))


def _robot_fields(body):
    name, model, serial_no = s(body.get("name")), s(body.get("model")), s(body.get("serialNo"))
    if not name or not model or not serial_no:
        raise BizError("机器人名称、型号、序列号不能为空")
    status = s(body.get("status")) or "OFFLINE"
    battery = to_dec(body.get("battery"))
    px = to_dec(body.get("positionX"))
    py = to_dec(body.get("positionY"))
    return (
        name,
        model,
        serial_no,
        status,
        Decimal("100") if battery is None else battery,
        Decimal("0") if px is None else px,
        Decimal("0") if py is None else py,
        s(body.get("ipAddress")),
        s(body.get("remark")),
    )


@app.post("/api/robots")
def add_robot():
    require_admin()
    name, model, serial_no, status, battery, px, py, ip, remark = _robot_fields(
        request.get_json(silent=True) or {}
    )
    if query_one("SELECT COUNT(*) AS c FROM robot WHERE serial_no=%s", (serial_no,))["c"] > 0:
        raise BizError("序列号已存在")
    exec_sql(
        "INSERT INTO robot(name, model, serial_no, status, battery, position_x, position_y, ip_address, remark) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (name, model, serial_no, status, battery, px, py, ip, remark),
    )
    return jsonify(success=True)


@app.put("/api/robots/<int:rid>")
def update_robot(rid):
    require_admin()
    name, model, serial_no, status, battery, px, py, ip, remark = _robot_fields(
        request.get_json(silent=True) or {}
    )
    if (
        query_one(
            "SELECT COUNT(*) AS c FROM robot WHERE serial_no=%s AND id<>%s",
            (serial_no, rid),
        )["c"]
        > 0
    ):
        raise BizError("序列号已存在")
    exec_sql(
        "UPDATE robot SET name=%s, model=%s, serial_no=%s, status=%s, battery=%s, "
        "position_x=%s, position_y=%s, ip_address=%s, remark=%s WHERE id=%s",
        (name, model, serial_no, status, battery, px, py, ip, remark, rid),
    )
    return jsonify(success=True)


@app.delete("/api/robots/<int:rid>")
def delete_robot(rid):
    require_admin()
    if query_one("SELECT COUNT(*) AS c FROM robot_task WHERE robot_id=%s", (rid,))["c"] > 0:
        raise BizError("该机器人已有任务记录，不能删除")
    exec_sql("DELETE FROM robot WHERE id=%s", (rid,))
    return jsonify(success=True)


# ==================== 实验项目 ====================
@app.get("/api/experiments")
def list_experiments():
    etype = request.args.get("type")
    status = request.args.get("status")
    keyword = request.args.get("keyword")
    sql = (
        "SELECT e.id, e.name, e.type, e.owner_id AS ownerId, u.real_name AS ownerName, "
        "e.description, e.start_date AS startDate, e.end_date AS endDate, e.status, "
        "e.created_at AS createdAt FROM experiment e JOIN sys_user u ON e.owner_id = u.id "
        "WHERE 1=1"
    )
    args = []
    if etype:
        sql += " AND e.type=%s"
        args.append(etype)
    if status:
        sql += " AND e.status=%s"
        args.append(status)
    if keyword:
        sql += " AND e.name LIKE %s"
        args.append("%" + keyword + "%")
    sql += " ORDER BY e.id DESC"
    return jsonify(query_all(sql, tuple(args)))


def _exp_fields(body):
    name, etype, owner_id = s(body.get("name")), s(body.get("type")), to_int(body.get("ownerId"))
    if not name or not etype or owner_id is None:
        raise BizError("实验名称、类型、负责人不能为空")
    return (
        name,
        etype,
        owner_id,
        s(body.get("description")),
        s(body.get("startDate")),
        s(body.get("endDate")),
        s(body.get("status")) or "PLANNING",
    )


@app.post("/api/experiments")
def add_experiment():
    require_admin()
    name, etype, owner_id, desc, start, end, status = _exp_fields(
        request.get_json(silent=True) or {}
    )
    exec_sql(
        "INSERT INTO experiment(name, type, owner_id, description, start_date, end_date, status) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (name, etype, owner_id, desc, start, end, status),
    )
    return jsonify(success=True)


@app.put("/api/experiments/<int:exp_id>")
def update_experiment(exp_id):
    require_admin()
    name, etype, owner_id, desc, start, end, status = _exp_fields(
        request.get_json(silent=True) or {}
    )
    exec_sql(
        "UPDATE experiment SET name=%s, type=%s, owner_id=%s, description=%s, "
        "start_date=%s, end_date=%s, status=%s WHERE id=%s",
        (name, etype, owner_id, desc, start, end, status, exp_id),
    )
    return jsonify(success=True)


@app.delete("/api/experiments/<int:exp_id>")
def delete_experiment(exp_id):
    require_admin()
    if query_one("SELECT COUNT(*) AS c FROM robot_task WHERE experiment_id=%s", (exp_id,))["c"] > 0:
        raise BizError("该实验下已有任务，不能删除")
    exec_sql("DELETE FROM experiment WHERE id=%s", (exp_id,))
    return jsonify(success=True)


# ==================== 机器人任务 ====================
def _task_filters():
    where = " WHERE 1=1"
    args = []
    robot_id = to_int(request.args.get("robotId"))
    exp_id = to_int(request.args.get("experimentId"))
    status = request.args.get("status")
    task_type = request.args.get("taskType")
    keyword = request.args.get("keyword")
    if robot_id is not None:
        where += " AND t.robot_id=%s"
        args.append(robot_id)
    if exp_id is not None:
        where += " AND t.experiment_id=%s"
        args.append(exp_id)
    if status:
        where += " AND t.status=%s"
        args.append(status)
    if task_type:
        where += " AND t.task_type=%s"
        args.append(task_type)
    if keyword:
        where += " AND t.name LIKE %s"
        args.append("%" + keyword + "%")
    return where, args


@app.get("/api/tasks")
def list_tasks():
    where, args = _task_filters()
    page = int(request.args.get("page", 1))
    size = int(request.args.get("size", 10))
    sql = (
        "SELECT t.id, t.name, t.task_type AS taskType, t.robot_id AS robotId, "
        "r.name AS robotName, r.model AS robotModel, t.experiment_id AS experimentId, "
        "e.name AS experimentName, t.target_x AS targetX, t.target_y AS targetY, "
        "t.status, t.priority, t.created_by AS createdBy, u.real_name AS creatorName, "
        "t.created_at AS createdAt, t.remark "
        "FROM robot_task t JOIN robot r ON t.robot_id = r.id "
        "JOIN experiment e ON t.experiment_id = e.id "
        "JOIN sys_user u ON t.created_by = u.id" + where + " ORDER BY t.id DESC LIMIT %s OFFSET %s"
    )
    rows = query_all(sql, tuple(args + [size, (page - 1) * size]))
    total = query_one("SELECT COUNT(*) AS c FROM robot_task t" + where, tuple(args))["c"]
    return jsonify(list=rows, total=total, page=page, size=size)


@app.post("/api/tasks")
def add_task():
    body = request.get_json(silent=True) or {}
    name, task_type = s(body.get("name")), s(body.get("taskType"))
    robot_id, exp_id = to_int(body.get("robotId")), to_int(body.get("experimentId"))
    if not name or not task_type or robot_id is None or exp_id is None:
        raise BizError("任务名称、类型、机器人、所属实验不能为空")
    exec_sql(
        "INSERT INTO robot_task(name, task_type, robot_id, experiment_id, target_x, target_y, "
        "status, priority, created_by, remark) VALUES (%s,%s,%s,%s,%s,%s,'PENDING',%s,%s,%s)",
        (
            name,
            task_type,
            robot_id,
            exp_id,
            to_dec(body.get("targetX")),
            to_dec(body.get("targetY")),
            to_int(body.get("priority")) or 2,
            g.user["userId"],
            s(body.get("remark")),
        ),
    )
    return jsonify(success=True)


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    body = request.get_json(silent=True) or {}
    exec_sql(
        "UPDATE robot_task SET name=%s, task_type=%s, robot_id=%s, experiment_id=%s, "
        "target_x=%s, target_y=%s, status=%s, priority=%s, remark=%s WHERE id=%s",
        (
            s(body.get("name")),
            s(body.get("taskType")),
            to_int(body.get("robotId")),
            to_int(body.get("experimentId")),
            to_dec(body.get("targetX")),
            to_dec(body.get("targetY")),
            s(body.get("status")),
            to_int(body.get("priority")),
            s(body.get("remark")),
            task_id,
        ),
    )
    return jsonify(success=True)


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    if query_one("SELECT COUNT(*) AS c FROM task_record WHERE task_id=%s", (task_id,))["c"] > 0:
        raise BizError("该任务已有执行记录，不能删除")
    if query_one("SELECT COUNT(*) AS c FROM detection_result WHERE task_id=%s", (task_id,))["c"] > 0:
        raise BizError("该任务已有检测结果，不能删除")
    exec_sql("DELETE FROM robot_task WHERE id=%s", (task_id,))
    return jsonify(success=True)


# ==================== 执行记录 ====================
@app.get("/api/records")
def list_records():
    where = " WHERE 1=1"
    args = []
    task_id = to_int(request.args.get("taskId"))
    result = request.args.get("result")
    page = int(request.args.get("page", 1))
    size = int(request.args.get("size", 10))
    if task_id is not None:
        where += " AND r.task_id=%s"
        args.append(task_id)
    if result:
        where += " AND r.result=%s"
        args.append(result)
    sql = (
        "SELECT r.id, r.task_id AS taskId, t.name AS taskName, t.task_type AS taskType, "
        "rb.name AS robotName, r.start_time AS startTime, r.end_time AS endTime, "
        "r.duration_seconds AS durationSeconds, r.result, r.message, r.created_at AS createdAt "
        "FROM task_record r JOIN robot_task t ON r.task_id = t.id "
        "JOIN robot rb ON t.robot_id = rb.id" + where + " ORDER BY r.id DESC LIMIT %s OFFSET %s"
    )
    rows = query_all(sql, tuple(args + [size, (page - 1) * size]))
    total = query_one("SELECT COUNT(*) AS c FROM task_record r" + where, tuple(args))["c"]
    return jsonify(list=rows, total=total, page=page, size=size)


@app.post("/api/records")
def add_record():
    body = request.get_json(silent=True) or {}
    task_id = to_int(body.get("taskId"))
    start_time = s(body.get("startTime"))
    end_time = s(body.get("endTime"))
    result = s(body.get("result"))
    message = s(body.get("message"))
    if task_id is None or not start_time or not end_time or not result:
        raise BizError("任务、开始时间、结束时间、执行结果不能为空")
    if not query_one("SELECT id FROM robot_task WHERE id=%s", (task_id,)):
        raise BizError("任务不存在")

    conn = get_conn(autocommit=False)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO task_record(task_id, start_time, end_time, duration_seconds, result, message) "
                "VALUES (%s,%s,%s,GREATEST(TIMESTAMPDIFF(SECOND,%s,%s),0),%s,%s)",
                (task_id, start_time, end_time, start_time, end_time, result, message),
            )
            # 记录执行结果后，同步更新任务状态
            task_status = "FAILED" if result == "FAILED" else "COMPLETED"
            cur.execute("UPDATE robot_task SET status=%s WHERE id=%s", (task_status, task_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return jsonify(success=True)


@app.put("/api/records/<int:rec_id>")
def update_record(rec_id):
    body = request.get_json(silent=True) or {}
    start_time, end_time = s(body.get("startTime")), s(body.get("endTime"))
    exec_sql(
        "UPDATE task_record SET start_time=%s, end_time=%s, "
        "duration_seconds=GREATEST(TIMESTAMPDIFF(SECOND,%s,%s),0), result=%s, message=%s WHERE id=%s",
        (
            start_time,
            end_time,
            start_time,
            end_time,
            s(body.get("result")),
            s(body.get("message")),
            rec_id,
        ),
    )
    return jsonify(success=True)


@app.delete("/api/records/<int:rec_id>")
def delete_record(rec_id):
    exec_sql("DELETE FROM task_record WHERE id=%s", (rec_id,))
    return jsonify(success=True)


# ==================== 视觉检测结果 ====================
@app.get("/api/detections")
def list_detections():
    where = " WHERE 1=1"
    args = []
    obj_class = request.args.get("objectClass")
    min_conf = to_dec(request.args.get("minConfidence"))
    task_id = to_int(request.args.get("taskId"))
    page = int(request.args.get("page", 1))
    size = int(request.args.get("size", 10))
    if obj_class:
        where += " AND d.object_class=%s"
        args.append(obj_class)
    if min_conf is not None:
        where += " AND d.confidence >= %s"
        args.append(min_conf)
    if task_id is not None:
        where += " AND d.task_id=%s"
        args.append(task_id)
    sql = (
        "SELECT d.id, d.task_id AS taskId, t.name AS taskName, rb.name AS robotName, "
        "d.image_path AS imagePath, d.object_class AS objectClass, d.confidence, "
        "d.bbox_x1 AS bboxX1, d.bbox_y1 AS bboxY1, d.bbox_x2 AS bboxX2, d.bbox_y2 AS bboxY2, "
        "d.model_version AS modelVersion, d.detected_at AS detectedAt "
        "FROM detection_result d JOIN robot_task t ON d.task_id = t.id "
        "JOIN robot rb ON t.robot_id = rb.id" + where + " ORDER BY d.id DESC LIMIT %s OFFSET %s"
    )
    rows = query_all(sql, tuple(args + [size, (page - 1) * size]))
    total = query_one("SELECT COUNT(*) AS c FROM detection_result d" + where, tuple(args))["c"]
    return jsonify(list=rows, total=total, page=page, size=size)


def _det_fields(body):
    task_id = to_int(body.get("taskId"))
    image_path = s(body.get("imagePath"))
    obj_class = s(body.get("objectClass"))
    confidence = to_dec(body.get("confidence"))
    if task_id is None or not image_path or not obj_class or confidence is None:
        raise BizError("任务、图片路径、检测类别、置信度不能为空")
    return (
        task_id,
        image_path,
        obj_class,
        confidence,
        to_int(body.get("bboxX1")),
        to_int(body.get("bboxY1")),
        to_int(body.get("bboxX2")),
        to_int(body.get("bboxY2")),
        s(body.get("modelVersion")) or "yolov8n",
    )


@app.post("/api/detections")
def add_detection():
    vals = _det_fields(request.get_json(silent=True) or {})
    exec_sql(
        "INSERT INTO detection_result(task_id, image_path, object_class, confidence, "
        "bbox_x1, bbox_y1, bbox_x2, bbox_y2, model_version) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        vals,
    )
    return jsonify(success=True)


@app.put("/api/detections/<int:det_id>")
def update_detection(det_id):
    vals = _det_fields(request.get_json(silent=True) or {})
    exec_sql(
        "UPDATE detection_result SET task_id=%s, image_path=%s, object_class=%s, confidence=%s, "
        "bbox_x1=%s, bbox_y1=%s, bbox_x2=%s, bbox_y2=%s, model_version=%s WHERE id=%s",
        vals + (det_id,),
    )
    return jsonify(success=True)


@app.delete("/api/detections/<int:det_id>")
def delete_detection(det_id):
    exec_sql("DELETE FROM detection_result WHERE id=%s", (det_id,))
    return jsonify(success=True)


# ==================== 数据概览 ====================
@app.get("/api/dashboard/summary")
def dashboard():
    total_tasks = query_one("SELECT COUNT(*) AS c FROM robot_task")["c"]
    completed = query_one("SELECT COUNT(*) AS c FROM robot_task WHERE status='COMPLETED'")["c"]
    res = {
        "robotTotal": query_one("SELECT COUNT(*) AS c FROM robot")["c"],
        "idleCount": query_one("SELECT COUNT(*) AS c FROM robot WHERE status='IDLE'")["c"],
        "busyCount": query_one("SELECT COUNT(*) AS c FROM robot WHERE status='BUSY'")["c"],
        "offlineCount": query_one("SELECT COUNT(*) AS c FROM robot WHERE status='OFFLINE'")["c"],
        "errorCount": query_one("SELECT COUNT(*) AS c FROM robot WHERE status='ERROR'")["c"],
        "taskTotal": total_tasks,
        "completedCount": completed,
        "runningCount": query_one("SELECT COUNT(*) AS c FROM robot_task WHERE status='RUNNING'")["c"],
        "pendingCount": query_one("SELECT COUNT(*) AS c FROM robot_task WHERE status='PENDING'")["c"],
        "failedCount": query_one("SELECT COUNT(*) AS c FROM robot_task WHERE status='FAILED'")["c"],
        "completionRate": round(completed * 100.0 / total_tasks, 1) if total_tasks else 0,
        "detectionTotal": query_one("SELECT COUNT(*) AS c FROM detection_result")["c"],
        "taskStatusStats": query_all(
            "SELECT status, COUNT(*) AS taskCount FROM robot_task GROUP BY status ORDER BY taskCount DESC"
        ),
        "classStats": query_all(
            "SELECT object_class AS objectClass, COUNT(*) AS detectCount, "
            "ROUND(AVG(confidence),4) AS avgConfidence FROM detection_result "
            "GROUP BY object_class ORDER BY detectCount DESC"
        ),
        "robotTaskStats": query_all(
            "SELECT r.name AS robotName, COUNT(t.id) AS totalTasks, "
            "SUM(CASE WHEN t.status='COMPLETED' THEN 1 ELSE 0 END) AS completedTasks "
            "FROM robot r LEFT JOIN robot_task t ON t.robot_id = r.id "
            "GROUP BY r.id, r.name ORDER BY totalTasks DESC"
        ),
    }
    return jsonify(res)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
