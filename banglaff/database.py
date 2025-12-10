import sqlite3
import json
from datetime import date

DB_NAME = "database.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            market TEXT,
            field TEXT,
            value TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS old_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT,
            json_data TEXT
        )
    """)

    conn.commit()

    # Insert default admin
    cur.execute("SELECT COUNT(*) FROM admin")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO admin(username,password) VALUES('admin','1234')")
        conn.commit()

    # Insert default markets if empty
    cur.execute("SELECT COUNT(*) FROM records")
    if cur.fetchone()[0] == 0:

        # BANGLA FF
        cur.execute("INSERT INTO records VALUES (NULL,'bangla_ff','r2','-,-,-,-,-,-,-,-')")
        cur.execute("INSERT INTO records VALUES (NULL,'bangla_ff','r3','-,-,-,-,-,-,-,-')")

        # FF KOLKATA
        cur.execute("INSERT INTO records VALUES (NULL,'ff_kolkata','r2','-,-,-,-,-,-,-,-')")
        cur.execute("INSERT INTO records VALUES (NULL,'ff_kolkata','r3','-,-,-,-,-,-,-,-')")

        # MAIN BAZAR
        cur.execute("INSERT INTO records VALUES (NULL,'main_bazar','market','MAIN BAZAR')")
        cur.execute("INSERT INTO records VALUES (NULL,'main_bazar','open','')")
        cur.execute("INSERT INTO records VALUES (NULL,'main_bazar','close','')")
        cur.execute("INSERT INTO records VALUES (NULL,'main_bazar','r1','-,-')")
        cur.execute("INSERT INTO records VALUES (NULL,'main_bazar','r2','-,-')")

        # PK MUMBAI
        cur.execute("INSERT INTO records VALUES (NULL,'pk_mumbai','market','PK MAIN MUMBAI')")
        cur.execute("INSERT INTO records VALUES (NULL,'pk_mumbai','open','')")
        cur.execute("INSERT INTO records VALUES (NULL,'pk_mumbai','close','')")
        cur.execute("INSERT INTO records VALUES (NULL,'pk_mumbai','r1','-,-')")
        cur.execute("INSERT INTO records VALUES (NULL,'pk_mumbai','r2','-,-')")

        conn.commit()

    conn.close()


def load_data():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT market,field,value FROM records")
    rows = cur.fetchall()
    conn.close()

    data = {}

    for market, field, value in rows:
        if market not in data:
            data[market] = {}

        if "," in value:
            data[market][field] = value.split(",")
        else:
            data[market][field] = value

    return data


def update_market(market, values_dict):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("DELETE FROM records WHERE market=?", (market,))

    for field, value in values_dict.items():
        if isinstance(value, list):
            value = ",".join(value)
        cur.execute("INSERT INTO records(market,field,value) VALUES(?,?,?)",
                    (market, field, value))

    conn.commit()
    conn.close()


def save_history():
    # Load current data
    data = load_data()

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("INSERT INTO old_records(record_date,json_data) VALUES(?,?)",
                (date.today().isoformat(), json.dumps(data)))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT record_date,json_data FROM old_records ORDER BY id DESC")
    rows = cur.fetchall()

    conn.close()

    result = []
    for d, js in rows:
        try:
            result.append({"date": d, "data": json.loads(js)})
        except:
            pass

    return result


def update_admin(username, password):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("UPDATE admin SET username=?, password=? WHERE id=1",
                (username, password))

    conn.commit()
    conn.close()


def get_admin():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT username,password FROM admin WHERE id=1")
    row = cur.fetchone()

    conn.close()

    return row
