
import sqlite3
import hashlib
import secrets
import hmac
import os
import re


DATABASE_NAME = "data_cleaner.db"

PASSWORD_ITERATIONS = 600000
PASSWORD_ALGORITHM = "pbkdf2_sha256"


# =====================================
# SUPER ADMIN SETTINGS
# =====================================

def get_super_admin_email():
    try:
        import streamlit as st
        email = st.secrets.get("SUPER_ADMIN_EMAIL", "")
    except Exception:
        email = os.getenv("SUPER_ADMIN_EMAIL", "")

    return str(email or "").strip().lower()


def get_super_admin_password():
    try:
        import streamlit as st
        password = st.secrets.get("SUPER_ADMIN_PASSWORD", "")
    except Exception:
        password = os.getenv("SUPER_ADMIN_PASSWORD", "")

    return str(password or "")


# =====================================
# DATABASE CONNECTION
# =====================================

def create_connection():
    conn = sqlite3.connect(
        DATABASE_NAME,
        timeout=30
    )

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")

    return conn


# =====================================
# PASSWORD SECURITY
# =====================================

def hash_password(password):
    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS
    )

    return (
        f"{PASSWORD_ALGORITHM}${PASSWORD_ITERATIONS}$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_password):
    if not isinstance(password, str):
        return False

    if not isinstance(stored_password, str):
        return False

    if stored_password.startswith(f"{PASSWORD_ALGORITHM}$"):
        try:
            algorithm, iterations, salt, original_hash = (
                stored_password.split("$")
            )

            if algorithm != PASSWORD_ALGORITHM:
                return False

            iterations = int(iterations)

            # Prevent unreasonable iteration values.
            if not 100000 <= iterations <= 2000000:
                return False

            salt_bytes = bytes.fromhex(salt)
            original_hash_bytes = bytes.fromhex(original_hash)

            if len(salt_bytes) != 16:
                return False

            if len(original_hash_bytes) != 32:
                return False

            new_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt_bytes,
                iterations
            )

            return hmac.compare_digest(
                new_hash,
                original_hash_bytes
            )

        except (ValueError, TypeError):
            return False

    # Legacy SHA256 password support.
    old_hash = hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()

    return hmac.compare_digest(
        old_hash,
        stored_password
    )


# =====================================
# DATABASE TABLES
# =====================================

def create_users_table():
    conn = create_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user'
            )
        """)

        conn.commit()

    finally:
        conn.close()


def create_datasets_table():
    conn = create_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS datasets (
                dataset_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
            )
        """)

        conn.commit()

    finally:
        conn.close()


def create_cleaning_history_table():
    conn = create_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cleaning_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                dataset_id INTEGER,
                cleaning_score INTEGER,
                rows_removed INTEGER DEFAULT 0,
                cleaning_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id),
                FOREIGN KEY (dataset_id)
                    REFERENCES datasets(dataset_id)
            )
        """)

        conn.commit()

    finally:
        conn.close()


# =====================================
# DATABASE MIGRATION
# =====================================

def migrate_database():
    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(users)")
        columns = {row[1] for row in cursor.fetchall()}

        if "role" not in columns:
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN role TEXT DEFAULT 'user'
            """)

        conn.commit()

    finally:
        conn.close()


# =====================================
# INITIALIZE DATABASE
# =====================================

def initialize_database():
    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user'
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS datasets (
                dataset_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cleaning_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                dataset_id INTEGER,
                cleaning_score INTEGER,
                rows_removed INTEGER DEFAULT 0,
                cleaning_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(user_id),
                FOREIGN KEY (dataset_id)
                    REFERENCES datasets(dataset_id)
            )
        """)

        # Migration for older databases.
        cursor.execute("PRAGMA table_info(users)")
        columns = {row[1] for row in cursor.fetchall()}

        if "role" not in columns:
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN role TEXT DEFAULT 'user'
            """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_datasets_user
            ON datasets(user_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_user
            ON cleaning_history(user_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_users_email
            ON users(email)
        """)

        conn.commit()

    finally:
        conn.close()


# =====================================
# USER REGISTRATION
# =====================================

def register_user(name, email, password):
    name = str(name or "").strip()
    email = str(email or "").strip().lower()

    if not name or not email or not password:
        return False, "All fields are required!"

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid email address!"

    if len(password) < 8:
        return False, "Password must contain at least 8 characters!"

    hashed_password = hash_password(password)

    conn = create_connection()

    try:
        conn.execute("""
            INSERT INTO users (
                name,
                email,
                password,
                role
            )
            VALUES (?, ?, ?, 'user')
        """, (
            name,
            email,
            hashed_password
        ))

        conn.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:
        return False, "Email already registered!"

    finally:
        conn.close()


# =====================================
# SUPER ADMIN INITIALIZATION
# =====================================

def ensure_super_admin(email):
    email = str(email or "").strip().lower()
    configured_email = get_super_admin_email()

    if not configured_email or email != configured_email:
        return False

    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET role = 'super_admin'
            WHERE email = ?
        """, (email,))

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()


# =====================================
# USER LOGIN
# =====================================

def login_user(email, password):
    email = str(email or "").strip().lower()

    if not email or not password:
        return False, "Invalid email or password!"

    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                user_id,
                name,
                email,
                password,
                role
            FROM users
            WHERE email = ?
        """, (email,))

        user = cursor.fetchone()

        if user is None:
            return False, "Invalid email or password!"

        stored_password = user[3]

        if not verify_password(password, stored_password):
            return False, "Invalid email or password!"

        # Upgrade legacy SHA256 hashes after successful login.
        if not stored_password.startswith(f"{PASSWORD_ALGORITHM}$"):
            upgraded_password = hash_password(password)

            cursor.execute("""
                UPDATE users
                SET password = ?
                WHERE user_id = ?
            """, (
                upgraded_password,
                user[0]
            ))

        configured_email = get_super_admin_email()

        if configured_email and email == configured_email:
            cursor.execute("""
                UPDATE users
                SET role = 'super_admin'
                WHERE user_id = ?
            """, (user[0],))

            role = "super_admin"

        else:
            role = user[4] or "user"

        conn.commit()

        user_data = (
            user[0],
            user[1],
            user[2],
            role
        )

        return True, user_data

    finally:
        conn.close()


# =====================================
# CHECK USER
# =====================================

def check_user(email):
    email = str(email or "").strip().lower()

    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT email, role
            FROM users
            WHERE email = ?
        """, (email,))

        return cursor.fetchone()

    finally:
        conn.close()


# =====================================
# GET USER ROLE
# =====================================

def get_user_role(email):
    result = check_user(email)

    return result[1] if result else None


# =====================================
# CHECK SUPER ADMIN
# =====================================

def is_super_admin(email):
    email = str(email or "").strip().lower()
    configured_email = get_super_admin_email()

    if not configured_email or email != configured_email:
        return False

    return get_user_role(email) == "super_admin"


# =====================================
# MAKE ADMIN
# SUPER ADMIN ONLY
# =====================================

def make_admin(email, performed_by=None):
    email = str(email or "").strip().lower()
    performed_by = str(performed_by or "").strip().lower()

    if not email or not performed_by:
        return False

    conn = create_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        configured_email = get_super_admin_email()

        cursor.execute("""
            SELECT role
            FROM users
            WHERE email = ?
        """, (performed_by,))

        actor = cursor.fetchone()

        if (
            not configured_email
            or performed_by != configured_email
            or not actor
            or actor[0] != "super_admin"
            or email == configured_email
        ):
            conn.rollback()
            return False

        cursor.execute("""
            UPDATE users
            SET role = 'admin'
            WHERE email = ?
            AND role = 'user'
        """, (email,))

        changed = cursor.rowcount > 0
        conn.commit()

        return changed

    finally:
        conn.close()


# =====================================
# REMOVE ADMIN
# SUPER ADMIN ONLY
# =====================================

def remove_admin(email, performed_by=None):
    email = str(email or "").strip().lower()
    performed_by = str(performed_by or "").strip().lower()

    if not email or not performed_by:
        return False

    conn = create_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        configured_email = get_super_admin_email()

        cursor.execute("""
            SELECT role
            FROM users
            WHERE email = ?
        """, (performed_by,))

        actor = cursor.fetchone()

        if (
            not configured_email
            or performed_by != configured_email
            or not actor
            or actor[0] != "super_admin"
            or email == configured_email
        ):
            conn.rollback()
            return False

        cursor.execute("""
            UPDATE users
            SET role = 'user'
            WHERE email = ?
            AND role = 'admin'
        """, (email,))

        changed = cursor.rowcount > 0
        conn.commit()

        return changed

    finally:
        conn.close()


# =====================================
# TOTAL USERS
# =====================================

def get_total_users():
    conn = create_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")

        return cursor.fetchone()[0]

    finally:
        conn.close()


# =====================================
# GET ALL USERS
# =====================================

def get_all_users():
    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                user_id,
                name,
                email,
                role
            FROM users
            ORDER BY user_id DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()


# =====================================
# SAVE DATASET
# =====================================

def save_dataset(user_id, file_name):
    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO datasets (
                user_id,
                file_name
            )
            VALUES (?, ?)
        """, (
            user_id,
            str(file_name)
        ))

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


# =====================================
# GET USER DATASETS
# =====================================

def get_user_datasets(user_id):
    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                dataset_id,
                file_name,
                upload_date
            FROM datasets
            WHERE user_id = ?
            ORDER BY dataset_id DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:
        conn.close()


# =====================================
# SAVE CLEANING HISTORY
# =====================================

def save_cleaning_history(
    user_id,
    dataset_id,
    cleaning_score,
    rows_removed
):
    if dataset_id is None:
        raise ValueError("Dataset ID is required!")

    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT dataset_id
            FROM datasets
            WHERE dataset_id = ?
            AND user_id = ?
        """, (
            dataset_id,
            user_id
        ))

        if cursor.fetchone() is None:
            raise ValueError(
                "Dataset does not belong to this user!"
            )

        cursor.execute("""
            INSERT INTO cleaning_history (
                user_id,
                dataset_id,
                cleaning_score,
                rows_removed
            )
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            dataset_id,
            int(cleaning_score),
            int(rows_removed)
        ))

        conn.commit()

        return cursor.lastrowid

    finally:
        conn.close()


# =====================================
# GET USER CLEANING HISTORY
# =====================================

def get_user_cleaning_history(user_id):
    conn = create_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                history_id,
                dataset_id,
                cleaning_score,
                rows_removed,
                cleaning_date
            FROM cleaning_history
            WHERE user_id = ?
            ORDER BY history_id DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:
        conn.close()


# =====================================
# CHECK USERS TABLE COLUMNS
# =====================================

def check_users_columns():
    conn = create_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(users)")

        return cursor.fetchall()

    finally:
        conn.close()


# =====================================
# RUN DATABASE
# =====================================

if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
