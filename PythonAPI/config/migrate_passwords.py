"""
Chuyển mật khẩu trong bảng Account từ plain text sang hash.

Chạy MỘT LẦN từ thư mục PythonAPI:
    python -m config.migrate_passwords

Script làm 2 việc (chạy lại nhiều lần vẫn an toàn):
  1. Nới cột Account.Password lên VARCHAR(255) để chứa chuỗi hash.
  2. Hash mọi mật khẩu còn ở dạng plain text.
"""
from config.db import get_connection
from config.security import hash_password, is_hashed

REQUIRED_LENGTH = 255


def widen_password_column(cursor):
    cursor.execute("""
        SELECT CHARACTER_MAXIMUM_LENGTH
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'Account' AND COLUMN_NAME = 'Password'
    """)
    row = cursor.fetchone()
    if row is None:
        raise RuntimeError("Khong tim thay cot Account.Password")

    current = row[0]
    if current != -1 and current < REQUIRED_LENGTH:  # -1 = VARCHAR(MAX)
        cursor.execute(f"ALTER TABLE Account ALTER COLUMN [Password] VARCHAR({REQUIRED_LENGTH}) NULL")
        print(f"Da noi cot Password: VARCHAR({current}) -> VARCHAR({REQUIRED_LENGTH})")
    else:
        print("Cot Password da du dai, bo qua")


def hash_plaintext_passwords(cursor):
    cursor.execute("SELECT AccountID, Password FROM Account")
    rows = cursor.fetchall()

    count = 0
    for account_id, stored in rows:
        if stored and not is_hashed(stored):
            cursor.execute("UPDATE Account SET Password=? WHERE AccountID=?",
                           (hash_password(stored), account_id))
            count += 1

    print(f"Da hash {count}/{len(rows)} tai khoan")


def main():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        widen_password_column(cursor)
        conn.commit()

        hash_plaintext_passwords(cursor)
        conn.commit()
        cursor.close()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
