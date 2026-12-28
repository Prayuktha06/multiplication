import os
from flask import Flask, render_template, request
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# MySQL connection configuration (override with environment variables if needed)
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "calculator_db"),
    "connection_timeout": 3,
}


def get_server_connection():
    """Connect to the MySQL server without selecting a specific database."""
    return mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        connection_timeout=DB_CONFIG["connection_timeout"],
    )


def get_db_connection():
    """Connect to the calculator_db MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)


def init_database():
    """Ensure the database and multiplication table exist."""
    connection = None
    cursor = None
    try:
        connection = get_server_connection()
        cursor = connection.cursor()
        db_name = DB_CONFIG["database"]
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
        cursor.execute(f"USE `{db_name}`")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS multiplication (
                id INT AUTO_INCREMENT PRIMARY KEY,
                num1 INT NOT NULL,
                num2 INT NOT NULL,
                result INT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def save_multiplication(num1, num2, result):
    """Insert a multiplication operation into MySQL."""
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        query = "INSERT INTO multiplication (num1, num2, result) VALUES (%s, %s, %s)"
        cursor.execute(query, (num1, num2, result))
        connection.commit()
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def fetch_all_records():
    """Fetch all stored multiplication records from MySQL."""
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, num1, num2, result FROM multiplication ORDER BY id ASC")
        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


@app.route("/", methods=["GET", "POST"])
def index():
    num1 = None
    num2 = None
    result = None
    error = None
    db_warning = None
    records = []

    db_ready = False

    if request.method == "POST":
        raw_num1 = request.form.get("num1", "").strip()
        raw_num2 = request.form.get("num2", "").strip()

        try:
            a = int(raw_num1)
            b = int(raw_num2)
            num1 = a
            num2 = b
            # Perform multiplication strictly using '*'
            result = a * b

            try:
                init_database()
                save_multiplication(a, b, result)
                db_ready = True
            except Error as db_err:
                db_warning = f"Calculation succeeded, but MySQL storage failed: {db_err}"
        except ValueError:
            error = "Please enter valid integer values for both numbers."

    if db_warning is None:
        try:
            if not db_ready:
                init_database()
            records = fetch_all_records()
        except Error as db_err:
            db_warning = f"Could not connect to MySQL database ({DB_CONFIG['database']}): {db_err}"

    return render_template(
        "index.html",
        num1=num1,
        num2=num2,
        result=result,
        error=error,
        db_warning=db_warning,
        records=records,
    )


if __name__ == "__main__":
    try:
        init_database()
        print(f"Database '{DB_CONFIG['database']}' and table 'multiplication' are ready.")
    except Error as db_err:
        print(f"Warning: Could not initialize MySQL on startup: {db_err}")
        print("Start MySQL and verify DB_HOST, DB_USER, DB_PASSWORD, and DB_PORT settings.")

    app.run(host="127.0.0.1", port=5000, debug=True)
