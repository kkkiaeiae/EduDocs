"""
9-қадам (9-апта, «Деректерді анықтау тілі – DDL»).
Кестелерді құру және байланыстарды орнату, дәрістегі практикалық тапсырмалар.

Барлық CREATE командалары schema.sql файлында жазылған. Скрипт оларды
орындап, құрылған кестелерді және сыртқы кілттерді экранға шығарады.
"""
import sqlite3

from database import DB_PATH, SCHEMA_PATH

print("=" * 64)
print("9-ҚАДАМ (9-апта). DDL: КЕСТЕЛЕРДІ ҚҰРУ ЖӘНЕ ӨЗГЕРТУ")
print("=" * 64)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Скрипт қайта іске қосылса, бұрынғы кестелер жойылады
cursor.execute("PRAGMA foreign_keys = OFF")
for kind, name in cursor.execute(
        "SELECT type, name FROM sqlite_master WHERE type IN ('view', 'table')").fetchall():
    cursor.execute(f'DROP {kind.upper()} IF EXISTS "{name}"')

# schema.sql файлындағы барлық командаларды орындау
cursor.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
cursor.execute("PRAGMA foreign_keys = ON")

# Құрылған нысандар (жүйелік каталог sqlite_master арқылы)
labels = {"table": "Кестелер", "index": "Индекстер", "view": "Көріністер", "trigger": "Триггерлер"}
for kind, label in labels.items():
    names = [r[0] for r in cursor.execute(
        "SELECT name FROM sqlite_master WHERE type = ? AND name NOT LIKE 'sqlite_%' "
        "ORDER BY rowid", (kind,))]
    print(f"{label} ({len(names)}): {', '.join(names)}")

# Кестелер арасындағы байланыстар: PRAGMA foreign_key_list
print("\nСыртқы кілттер (кестелер арасындағы байланыстар):")
for table in ("documents", "document_students"):
    fks = cursor.execute(f"PRAGMA foreign_key_list({table})").fetchall()
    for fk in sorted(fks, key=lambda r: -r[0]):        # жариялану ретімен
        # fk: (id, seq, кесте, өріс, сілтеме өрісі, on_update, on_delete, match)
        print(f"  {table + '.' + fk[3]:<30} → {fk[2]}.{fk[4]}   [ON DELETE {fk[6]}]")

# --- Дәрістегі практикалық тапсырмалар (EduDocs кестелерінде) ---
# 01–02: кестелер, PRIMARY KEY, NOT NULL, құрама PK және екі FOREIGN KEY жоғарыда құрылды
pk = [c[1] for c in cursor.execute("PRAGMA table_info(document_students)") if c[5]]
print("\n01–02. document_students: құрама PRIMARY KEY", tuple(pk), "+ 2 FOREIGN KEY")

# 03: кесте құрылымын өзгерту – phone бағанын қосу және PRAGMA арқылы тексеру
cursor.execute("ALTER TABLE students ADD COLUMN phone TEXT")
print("03. ALTER TABLE students ADD COLUMN phone →",
      [c[1] for c in cursor.execute("PRAGMA table_info(students)")])
cursor.execute("ALTER TABLE students DROP COLUMN phone")        # SQLite 3.35+
print("    ALTER TABLE students DROP COLUMN phone → бастапқы құрылымға қайтарылды")

# 04: индекс пен көрініс құру
cursor.execute("CREATE INDEX idx_students_name ON students(full_name)")
cursor.execute("CREATE VIEW v_first_year AS SELECT record_book, full_name, group_name "
               "FROM students WHERE course = 1")
print("04. CREATE INDEX idx_students_name; CREATE VIEW v_first_year →",
      [r[0] for r in cursor.execute("SELECT name FROM sqlite_schema "
                                    "WHERE name IN ('idx_students_name', 'v_first_year')")])

# 05: шектеулердің жұмысын тексеру (сынақ жолдары кейін ROLLBACK арқылы болдырылмайды)
print("05. Шектеулерді тексеру:")
cursor.execute("INSERT INTO students (record_book, full_name, group_name, course, email) "
               "VALUES ('900001', 'Сынақ А', 'ЖИТ-25-1', 2, 'test@univ.example.com')")
cursor.execute("INSERT INTO departments (name, short_name) VALUES ('Сынақ кафедрасы', 'СК')")
cursor.execute("INSERT INTO document_types (code, name, category) VALUES ('ТЕСТ', 'Сынақ', 'нормативтік')")
cursor.execute("INSERT INTO documents (reg_number, type_id, title, doc_date, academic_year, department_id) "
               "VALUES ('ТЕСТ-2026/001', 1, 'Сынақ құжат', '2026-11-13', '2026-2027', 1)")
status = cursor.execute("SELECT status FROM documents WHERE reg_number = 'ТЕСТ-2026/001'").fetchone()[0]
print(f"    DEFAULT: status көрсетілмеді → '{status}'")
tests = [
    ("қайталанған email (UNIQUE)",
     "INSERT INTO students (record_book, full_name, group_name, course, email) "
     "VALUES ('900002', 'Сынақ Ә', 'ЖИТ-25-1', 2, 'test@univ.example.com')"),
    ("жоқ document_id (FOREIGN KEY)",
     "INSERT INTO document_students (document_id, student_id) VALUES (999, 1)"),
    ("course = 5 (CHECK)",
     "INSERT INTO students (record_book, full_name, group_name, course) VALUES ('900003', 'Сынақ Б', 'ЖИТ-25-1', 5)"),
    ("аты-жөнісіз (NOT NULL)",
     "INSERT INTO students (record_book, group_name, course) VALUES ('900004', 'ЖИТ-25-1', 1)"),
]
for label, sql in tests:
    try:
        cursor.execute(sql)
        print(f"    {label:<31} → енгізілді (күтілмеген нәтиже)")
    except sqlite3.IntegrityError as error:
        print(f"    {label:<31} → {error}")
conn.rollback()                       # сынақ жолдары базада қалмайды

conn.commit()
conn.close()
print("\n9-қадам аяқталды.")
