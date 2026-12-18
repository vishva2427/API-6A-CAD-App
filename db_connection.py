import os
import sqlite3

def get_connection():
    db_path = os.path.join(os.path.dirname(__file__), "api6a_cad.db")
    connection = sqlite3.connect(db_path)
    return connection