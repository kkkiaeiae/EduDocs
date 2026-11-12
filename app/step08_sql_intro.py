"""
8-қадам (8-апта, «SQL тіліне кіріспе»).

SQL командаларының бес тобынан бір-бір мысал: DDL, DML, DQL, DCL, TCL.
SQLite-та GRANT/REVOKE жоқ, сондықтан DCL рөлі EduDocs қосымшасындағы
рөлдер (admin / visitor) арқылы көрсетіледі. Негізгі база өзгермейді.
"""
from database import connect, print_rows

print("=" * 64)
print("8-ҚАДАМ (8-апта). SQL КОМАНДАЛАРЫНЫҢ ТОПТАРЫ")
print("=" * 64)

conn = connect()
conn.isolation_level = None            # транзакцияны BEGIN командасымен өзіміз басқарамыз
cur = conn.cursor()

# DDL – құрылымды анықтау: CREATE, ALTER, DROP
print("DDL:")
cur.execute("CREATE TEMP TABLE rooms (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
cur.execute("ALTER TABLE rooms ADD COLUMN seats INTEGER DEFAULT 30")
print("  CREATE TABLE rooms; ALTER TABLE rooms ADD COLUMN seats →",
      [c[1] for c in cur.execute("PRAGMA temp.table_info(rooms)")])

# DML – жолдармен жұмыс: INSERT, UPDATE, DELETE
print("DML:")
cur.executemany("INSERT INTO rooms (name, seats) VALUES (?, ?)",
                [("1-215 аудитория", 60), ("2-104 зертхана", 24), ("3-301 аудитория", 90)])
cur.execute("UPDATE rooms SET seats = 28 WHERE name LIKE '%зертхана'")
cur.execute("DELETE FROM rooms WHERE seats > 80")
print("  INSERT 3 жол; UPDATE 1 жол; DELETE 1 жол → қалғаны:", cur.execute("SELECT COUNT(*) FROM rooms").fetchone()[0])

# DQL – деректерді сұрау: SELECT
print_rows(cur.execute("SELECT name, seats FROM rooms ORDER BY seats DESC"), "DQL: SELECT … ORDER BY")

# TCL – транзакцияны басқару: BEGIN, SAVEPOINT, ROLLBACK TO, COMMIT
print("\nTCL:")
cur.execute("BEGIN")
cur.execute("INSERT INTO rooms (name) VALUES ('4-110 аудитория')")
cur.execute("SAVEPOINT before_error")
cur.execute("INSERT INTO rooms (name) VALUES ('қате енгізілген жол')")
cur.execute("ROLLBACK TO before_error")          # тек сақтау нүктесінен кейінгісі болдырылмайды
cur.execute("COMMIT")
print("  BEGIN → INSERT → SAVEPOINT → INSERT → ROLLBACK TO → COMMIT:",
      [r[0] for r in cur.execute("SELECT name FROM rooms")])

# DCL – қолжетімділікті басқару: GRANT/REVOKE орнына қосымшадағы рөлдер
print("\nDCL (SQLite-та GRANT/REVOKE жоқ – құқықтар қосымша деңгейінде):")
RIGHTS = {"admin": "SELECT, INSERT, UPDATE, DELETE – барлық құжаттар",
          "visitor": "SELECT – тек 'бекітілді' және 'мұрағатта' мәртебелі құжаттар"}
for username, role in cur.execute("SELECT username, role FROM users"):
    print(f"  {username:<6} ({role}): {RIGHTS[role]}")
visible = cur.execute("SELECT COUNT(*) FROM documents "
                      "WHERE status IN ('бекітілді', 'мұрағатта')").fetchone()[0]
total = cur.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
print(f"  qonaq көретін құжаттар: {visible} / {total}")

conn.close()
print("\n8-қадам аяқталды.")
