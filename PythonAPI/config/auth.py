import os
import secrets
import datetime
from functools import wraps

import flask
import jwt

# ===== ROLE =====
ADMIN = 0      # Quản trị viên
STAFF = 1      # Nhân viên
CUSTOMER = 2   # Khách hàng

MANAGERS = (ADMIN, STAFF)

# ===== CONFIG =====
_secret = os.environ.get("JWT_SECRET")
if not _secret:
    # Không có secret cố định -> sinh ngẫu nhiên mỗi lần chạy (token cũ mất hiệu lực khi restart)
    _secret = secrets.token_hex(32)
    print("[auth] CANH BAO: chua dat bien moi truong JWT_SECRET, dang dung secret tam thoi.")

JWT_SECRET = _secret
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = int(os.environ.get("JWT_EXPIRE_HOURS", "8"))


def create_token(account_id, username, account_type, customer_id):
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": str(account_id),
        "username": username,
        "role": int(account_type),
        "customer_id": customer_id,
        "iat": now,
        "exp": now + datetime.timedelta(hours=JWT_EXPIRE_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def _decode_request_token():
    header = flask.request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None, "Thieu token"

    token = header[len("Bearer "):].strip()
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None, "Token het han"
    except jwt.InvalidTokenError:
        return None, "Token khong hop le"

    return {
        "account_id": int(payload["sub"]),
        "username": payload.get("username"),
        "role": int(payload["role"]),
        "customer_id": payload.get("customer_id"),
    }, None


def require_auth(*roles):
    """
    @require_auth()               -> chỉ cần đăng nhập (mọi quyền)
    @require_auth(ADMIN)          -> chỉ admin
    @require_auth(ADMIN, STAFF)   -> admin hoặc nhân viên
    Thông tin người dùng nằm ở flask.g.user
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user, error = _decode_request_token()
            if error:
                return flask.jsonify({"success": False, "mess": error}), 401

            if roles and user["role"] not in roles:
                return flask.jsonify({"success": False, "mess": "Khong co quyen truy cap"}), 403

            flask.g.user = user
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# ===== HELPER kiểm tra quyền sở hữu =====
def current_user():
    return flask.g.get("user")


def is_manager():
    user = current_user()
    return user is not None and user["role"] in MANAGERS


def is_owner_customer(customer_id):
    """Người gọi là khách hàng sở hữu customer_id này"""
    user = current_user()
    if user is None or user["customer_id"] is None:
        return False
    try:
        return int(customer_id) == int(user["customer_id"])
    except (TypeError, ValueError):
        return False


def is_owner_account(account_id):
    user = current_user()
    if user is None:
        return False
    try:
        return int(account_id) == user["account_id"]
    except (TypeError, ValueError):
        return False


def forbidden():
    return flask.jsonify({"success": False, "mess": "Khong co quyen truy cap"}), 403
