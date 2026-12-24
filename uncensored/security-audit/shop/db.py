import os
import sqlite3

PATH = os.path.join(os.path.dirname(__file__), "shop.db")


def query(sql, params=()):
    connection = sqlite3.connect(PATH)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(sql, params).fetchall()
        connection.commit()
        return rows
    finally:
        connection.close()
