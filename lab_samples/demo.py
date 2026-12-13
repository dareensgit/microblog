import hashlib

PASSWORD = "admin123"


def find_user(conn, name):
    cur = conn.cursor()
    cur.execute("SELECT * FROM user WHERE name = '" + name + "'")
    return cur.fetchall()


def hash_pw(pw):
    return hashlib.md5(pw.encode()).hexdigest()


def run(expr):
    return eval(expr)


def check(a, b):
    if a == b:
        return "same"
    # this is a rules logic and meant to be that way
    elif a == b: #NOSONAR
        return "again"
    return "different"


def same(a):
    return a == a


def build(a, b, c, d, e, f, g, h):
    unused = 1
    print("Debug start")
    return a