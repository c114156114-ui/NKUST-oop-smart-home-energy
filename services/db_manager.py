import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager


# 取得專案根目錄
BASE_DIR = Path(__file__).resolve().parent.parent

# 資料檔案路徑
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "energy.db"
APPLIANCE_PATH = DATA_DIR / "appliances.json"


class DatabaseManager:
    """智慧家庭用電資料庫管理類別"""

    def __init__(self, db_path=None, appliance_path=None):
        self.db_path = Path(db_path) if db_path else DB_PATH
        self.appliance_path = (
            Path(appliance_path)
            if appliance_path
            else APPLIANCE_PATH
        )

        # 確保資料夾存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # 建立資料表
        self.create_table()

    # 建立資料庫連線
    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # 建立用電紀錄資料表
    def create_table(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS energy_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    room TEXT NOT NULL,
                    appliance TEXT NOT NULL,
                    watt INTEGER NOT NULL,
                    hours REAL NOT NULL,
                    is_standby INTEGER NOT NULL DEFAULT 0,
                    kwh REAL NOT NULL
                )
            """)

    # 讀取預設家電資料
    def get_appliances(self):
        if not self.appliance_path.exists():
            return []

        with open(
            self.appliance_path,
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    # 新增用電紀錄
    def add_record(self, record):
        watt = int(record["watt"])
        hours = float(record["hours"])

        if watt <= 0 or hours < 0:
            raise ValueError("瓦數必須大於 0，使用時數不可小於 0")

        kwh = round(watt * hours / 1000, 3)

        with self.connect() as conn:
            cursor = conn.execute("""
                INSERT INTO energy_records
                (date, room, appliance, watt, hours, is_standby, kwh)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                record["date"],
                record["room"],
                record["appliance"],
                watt,
                hours,
                int(bool(record.get("is_standby", False))),
                kwh
            ))

            return cursor.lastrowid

    # 查詢所有用電紀錄
    def get_records(self):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT * FROM energy_records
                ORDER BY date DESC, id DESC
            """).fetchall()

            return [
                self._convert_record(row)
                for row in rows
            ]

    # 依照編號查詢單筆紀錄
    def get_record(self, record_id):
        with self.connect() as conn:
            row = conn.execute("""
                SELECT * FROM energy_records
                WHERE id = ?
            """, (record_id,)).fetchone()

            if row is None:
                return None

            return self._convert_record(row)

    # 修改用電紀錄
    def update_record(self, record_id, updates):
        allowed_fields = {
            "date",
            "room",
            "appliance",
            "watt",
            "hours",
            "is_standby"
        }

        updates = {
            key: value
            for key, value in updates.items()
            if key in allowed_fields
        }

        if not updates:
            return False

        current = self.get_record(record_id)

        if current is None:
            return False

        current.update(updates)

        watt = int(current["watt"])
        hours = float(current["hours"])

        if watt <= 0 or hours < 0:
            raise ValueError("瓦數必須大於 0，使用時數不可小於 0")

        kwh = round(watt * hours / 1000, 3)

        updates["watt"] = watt
        updates["hours"] = hours
        updates["is_standby"] = int(
            bool(current["is_standby"])
        )
        updates["kwh"] = kwh

        fields = ", ".join(
            f"{field} = ?" for field in updates
        )

        values = list(updates.values())
        values.append(record_id)

        with self.connect() as conn:
            cursor = conn.execute(
                f"""
                UPDATE energy_records
                SET {fields}
                WHERE id = ?
                """,
                values
            )

            return cursor.rowcount > 0

    # 刪除用電紀錄
    def delete_record(self, record_id):
        with self.connect() as conn:
            cursor = conn.execute("""
                DELETE FROM energy_records
                WHERE id = ?
            """, (record_id,))

            return cursor.rowcount > 0

    def restore_record(self, record):
        """還原已刪除的用電紀錄，保留原本的 ID。"""
        watt = int(record["watt"])
        hours = float(record["hours"])

        if watt <= 0 or hours < 0:
            raise ValueError("瓦數必須大於 0，使用時數不可小於 0")

        kwh = round(watt * hours / 1000, 3)

        with self.connect() as conn:
            conn.execute("""
                INSERT INTO energy_records
                (id, date, room, appliance, watt, hours, is_standby, kwh)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record["id"],
                record["date"],
                record["room"],
                record["appliance"],
                watt,
                hours,
                int(bool(record.get("is_standby", False))),
                kwh
            ))

        return record["id"]

    # 將資料庫資料轉換成 Dictionary
    @staticmethod
    def _convert_record(row):
        record = dict(row)

        record["is_standby"] = bool(
            record["is_standby"]
        )

        return record
