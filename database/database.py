import sqlite3
from pathlib import Path


# ============================================================
# DATABASE PATH
# ============================================================

DB_PATH = Path(__file__).parent / "pawpal.db"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    return sqlite3.connect(DB_PATH)


# ============================================================
# CREATE TABLE
# ============================================================

def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            pet_type TEXT NOT NULL,
            breed TEXT NOT NULL,
            age REAL,
            requirement TEXT
        )
    """)

    conn.commit()
    conn.close()


# ============================================================
# SAVE PET
# ============================================================

def save_pet(name, pet_type, breed, age, requirement):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO pets (
            name,
            pet_type,
            breed,
            age,
            requirement
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        pet_type,
        breed,
        age,
        requirement
    ))

    pet_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return pet_id


# ============================================================
# LOAD LATEST PET
# ============================================================

def load_pet():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            pet_type,
            breed,
            age,
            requirement
        FROM pets
        ORDER BY id DESC
        LIMIT 1
    """)

    row = cursor.fetchone()

    conn.close()

    if row:
        return {
            "id": row[0],
            "name": row[1],
            "type": row[2],
            "breed": row[3],
            "age": row[4],
            "requirement": row[5],
        }

    return None


# ============================================================
# GET ALL PETS
# ============================================================

def get_all_pets():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            pet_type,
            breed,
            age,
            requirement
        FROM pets
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows


# ============================================================
# DELETE ONE PET BY ID
# ============================================================

def delete_pet_by_id(pet_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM pets
        WHERE id = ?
    """, (pet_id,))

    deleted_count = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted_count