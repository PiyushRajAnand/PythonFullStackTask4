import sqlite3
from werkzeug.security import generate_password_hash


DATABASE = "database.db"


def create_database():

    db = sqlite3.connect(DATABASE)

    # =====================================================
    # USERS TABLE
    # =====================================================

    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
                CHECK(role IN ('admin', 'user'))
        )
    """)

    # =====================================================
    # STUDENTS TABLE
    # =====================================================

    db.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)

    # =====================================================
    # DEFAULT ADMIN
    # =====================================================

    admin = db.execute(
        """
        SELECT id
        FROM users
        WHERE username = ?
        """,
        ("admin",)
    ).fetchone()

    if not admin:

        hashed_password = generate_password_hash(
            "admin123"
        )

        db.execute(
            """
            INSERT INTO users
            (username, password, role)
            VALUES (?, ?, ?)
            """,
            (
                "admin",
                hashed_password,
                "admin"
            )
        )

    # =====================================================
    # SAMPLE STUDENTS
    # =====================================================

    count = db.execute(
        """
        SELECT COUNT(*)
        FROM students
        """
    ).fetchone()[0]

    if count == 0:

        students = [

            (
                "Rahul Kumar",
                "rahul@example.com",
                "Computer Science"
            ),

            (
                "Ananya Singh",
                "ananya@example.com",
                "Information Technology"
            ),

            (
                "Piyush Anand",
                "piyush@example.com",
                "Computer Science"
            )

        ]

        db.executemany(
            """
            INSERT INTO students
            (name, email, course)
            VALUES (?, ?, ?)
            """,
            students
        )

    db.commit()
    db.close()

    print()
    print("====================================")
    print("DATABASE CREATED SUCCESSFULLY")
    print("====================================")
    print("Admin Username : admin")
    print("Admin Password : admin123")
    print("====================================")


if __name__ == "__main__":
    create_database()