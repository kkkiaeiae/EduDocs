"""
3-қадам (3-апта, «Деректер базасының өмірлік циклі»).

Өмірлік циклдің кезеңдері EduDocs жобасында қалай орындалғаны көрсетіледі,
ал «пайдалану және сүйемелдеу» кезеңі нақты әрекеттермен тексеріледі:
сақтық көшірме жасау, тұтастықты тексеру, файлды ықшамдау.
"""
import sqlite3

from database import BASE_DIR, DB_PATH, connect

print("=" * 64)
print("3-ҚАДАМ (3-апта). ДЕРЕКТЕР БАЗАСЫНЫҢ ӨМІРЛІК ЦИКЛІ")
print("=" * 64)

STAGES = [
    ("Талаптарды талдау",      "құжат түрлері, рөлдер, есептер тізімі (2.1-бөлім)"),
    ("Концептуалдық жобалау",  "ER-модель: 5 мән, 1:M және M:N байланыстар"),
    ("Логикалық жобалау",      "6 кесте, кілттер, 3ҚФ"),
    ("Физикалық жобалау",      "schema.sql: типтер, CHECK, индекстер, триггер"),
    ("Іске асыру",             "step01 – базаны құру, seed_data.py – толтыру"),
    ("Пайдалану және сүйемелдеу", "сақтық көшірме, тексеру, ықшамдау (төменде)"),
]
for i, (stage, done) in enumerate(STAGES, 1):
    print(f"{i}. {stage:<27} → {done}")

conn = connect()

# Пайдалану: базаның ағымдағы күйі
docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
print(f"\nПайдалану: базада {docs} құжат тіркелген.")

# Сүйемелдеу 1: сақтық көшірме (backup)
backup_path = BASE_DIR / "edudocs_backup.db"
with sqlite3.connect(backup_path) as backup:
    conn.backup(backup)
    copied = backup.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
backup.close()
print(f"Сақтық көшірме: {backup_path.name}, ондағы құжаттар саны – {copied}")

# Сүйемелдеу 2: тұтастықты және сыртқы кілттерді тексеру
print("PRAGMA integrity_check :", conn.execute("PRAGMA integrity_check").fetchone()[0])
broken = conn.execute("PRAGMA foreign_key_check").fetchall()
print("PRAGMA foreign_key_check:", "бұзылған сілтеме жоқ" if not broken else broken)

# Сүйемелдеу 3: файлды ықшамдау (VACUUM)
size_before = DB_PATH.stat().st_size
conn.execute("VACUUM")
print(f"VACUUM: файл өлшемі {size_before} → {DB_PATH.stat().st_size} байт")

conn.close()
print("\n3-қадам аяқталды.")
