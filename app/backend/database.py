import sqlite3
from app.backend.validation import FEATURES, INTEGER_LIMITS, FLOAT_LIMITS, CATEGORIES
from pathlib import Path

COLUMNS = ["PatientID"] + FEATURES + ["Diagnosis"]


class Database:
    def __init__(self):
        data_folder = Path(__file__).resolve().parent / "data"
        data_folder.mkdir(exist_ok=True)
        self.db_name = data_folder / "patients.db"
        self.create_table()

    # Создание таблицы пациентов, если её ещё нет
    def create_table(self):
        columns = []
        for name in COLUMNS:
            if name == "PatientID":
                columns.append(f"{name} INTEGER PRIMARY KEY")
            elif name == "Diagnosis":
                columns.append(f"{name} INTEGER")
            elif name in INTEGER_LIMITS or name in CATEGORIES:
                columns.append(f"{name} INTEGER")
            elif name in FLOAT_LIMITS:
                columns.append(f"{name} REAL")
        with sqlite3.connect(self.db_name) as connection:
            connection.execute(f"CREATE TABLE IF NOT EXISTS patients ({', '.join(columns)})")

    # Созранение всех пациентов в базу
    def save_patients(self, patients):
        placeholders = ", ".join(["?"] * len(COLUMNS))

        with sqlite3.connect(self.db_name) as connection:
            connection.executemany(f"INSERT OR REPLACE INTO patients VALUES ({placeholders})", patients)

    # Загрузка всех пациентов из базы
    def load_patients(self):
        with sqlite3.connect(self.db_name) as connection:
            data = connection.execute("SELECT * FROM patients ORDER BY rowid DESC")
            return data.fetchall()