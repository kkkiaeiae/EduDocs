"""
2-қадам (2-апта, «Деректер базасын басқару жүйелері»).

ДББЖ-нің негізгі функциялары SQLite мысалында: базаға қосылу және ажырату,
деректер сөздігі (жүйелік каталог), тұтастықты тексеру, транзакцияларды
басқару, бірнеше базамен жұмыс (ATTACH / DETACH).
"""
import sqlite3

from database import DB_PATH

print("=" * 64)
print("2-ҚАДАМ (2-апта). ДББЖ ЖӘНЕ ОНЫҢ ФУНКЦИЯЛАРЫ")
print("=" * 64)

# 1. Қосылу. SQLite – серверсіз, ендірілген ДББЖ: база – бір файл
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
print("ДББЖ: SQLite", sqlite3.sqlite_version, "| файл:", DB_PATH.name)

# 2. Деректер сөздігі: ДББЖ база құрылымы туралы метадеректерді сақтайды
print("\nДеректер сөздігі (sqlite_schema):")
for kind, n in cur.execute("SELECT type, COUNT(*) FROM sqlite_schema "
                           "WHERE name NOT LIKE 'sqlite_%' GROUP BY type"):
    print(f"  {kind:<8} {n}")

# 3. Тұтастықты басқару: сыртқы кілттерді тексеру әр қосылымда қосылады
cur.execute("PRAGMA foreign_keys = ON")
print("\nСыртқы кілттерді тексеру:", "қосулы" if cur.execute("PRAGMA foreign_keys").fetchone()[0] else "өшірулі")
print("Базаның тұтастығы (integrity_check):", cur.execute("PRAGMA integrity_check").fetchone()[0])

# 4. Транзакцияларды басқару: өзгеріс ROLLBACK арқылы болдырылмайды
before = cur.execute("SELECT COUNT(*) FROM students").fetchone()[0]
cur.execute("INSERT INTO students (record_book, full_name, group_name, course) "
            "VALUES ('999999', 'Сынақ Студент', 'ЖИТ-25-1', 2)")
during = cur.execute("SELECT COUNT(*) FROM students").fetchone()[0]
conn.rollback()
after = cur.execute("SELECT COUNT(*) FROM students").fetchone()[0]
print(f"\nТранзакция: дейін {before}, INSERT кейін {during}, ROLLBACK кейін {after}")

# 5. Бірнеше базамен жұмыс: мұрағат базасын қосу және ажырату
cur.execute("ATTACH DATABASE ? AS archive", (str(DB_PATH.with_name("archive.db")),))
print("\nATTACH кейін:", [r[1] for r in cur.execute("PRAGMA database_list")])
cur.execute("DETACH DATABASE archive")
print("DETACH кейін:", [r[1] for r in cur.execute("PRAGMA database_list")])

# 6. Ажырату
conn.close()
try:
    conn.execute("SELECT 1")
except sqlite3.ProgrammingError as error:
    print("\nҚосылым жабылды. Жабық қосылыммен жұмыс:", error)
print("2-қадам аяқталды.")
