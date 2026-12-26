import pymysql

# 数据库连接配置（与 sql/init_user.sql 对应）
DB_CONFIG = dict(
    host="localhost",
    port=3306,
    user="robot",
    password="robot123",
    database="robot_task",
    charset="utf8mb4",
    cursorclass=pymysql.cursors.DictCursor,
)


def get_conn(autocommit=True):
    return pymysql.connect(autocommit=autocommit, **DB_CONFIG)


def query_all(sql, args=()):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()
    finally:
        conn.close()


def query_one(sql, args=()):
    rows = query_all(sql, args)
    return rows[0] if rows else None


def exec_sql(sql, args=()):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.lastrowid
    finally:
        conn.close()
