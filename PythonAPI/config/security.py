import hmac

from werkzeug.security import generate_password_hash, check_password_hash

MIN_PASSWORD_LENGTH = 6

# Tiền tố của chuỗi hash do werkzeug sinh ra
_HASH_PREFIXES = ("scrypt:", "pbkdf2:")

# Hash giả để khi username không tồn tại vẫn tốn thời gian như bình thường
# (tránh dò username qua thời gian phản hồi)
_DUMMY_HASH = generate_password_hash("dummy-password-for-timing")


def hash_password(plain):
    return generate_password_hash(plain)


def is_hashed(stored):
    return isinstance(stored, str) and stored.startswith(_HASH_PREFIXES)


def verify_password(stored, plain):
    """
    So sánh mật khẩu người dùng nhập với giá trị trong DB.
    Trả về (đúng/sai, cần_hash_lại).
    cần_hash_lại = True khi DB còn lưu mật khẩu dạng plain text (dữ liệu cũ)
    và mật khẩu nhập vào đúng -> nên cập nhật sang dạng hash.
    """
    if plain is None:
        return False, False

    if not stored:
        check_password_hash(_DUMMY_HASH, plain)
        return False, False

    if is_hashed(stored):
        return check_password_hash(stored, plain), False

    # Dữ liệu cũ chưa hash
    ok = hmac.compare_digest(stored.encode("utf-8"), plain.encode("utf-8"))
    return ok, ok


def dummy_verify(plain):
    """Gọi khi không tìm thấy tài khoản, để thời gian xử lý giống khi có tài khoản."""
    check_password_hash(_DUMMY_HASH, plain or "")
