import os

import pyodbc

# Mỗi máy đặt biến môi trường DB_SERVER theo instance SQL Server của mình,
# ví dụ: localhost   |   localhost\SQLEXPRESS   |   localhost\NHDuc (mặc định)
DB_SERVER = os.environ.get("DB_SERVER", "localhost\\NHDuc")
DB_NAME = os.environ.get("DB_NAME", "BTL_API")


def get_connection():
    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(connection_string)
