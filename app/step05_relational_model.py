"""
5-қадам (5-апта, «Реляциялық деректер моделі»).

Дәріс жоспары бойынша: деректер типтері (SQLite сақтау кластары, күнмен
жұмыс), атрибуттар мен домендер, кілттер және 1:M, M:N байланыстар.
"""
import sqlite3

from database import connect, print_rows

print("=" * 64)
print("5-ҚАДАМ (5-апта). РЕЛЯЦИЯЛЫҚ ДЕРЕКТЕР МОДЕЛІ")
print("=" * 64)

conn = connect()
cur = conn.cursor()

# 1. Деректер типтері: SQLite-тің бес сақтау класы – typeof()
print_rows(cur.execute("""
    SELECT typeof(id) AS id, typeof(reg_number) AS reg_number, typeof(doc_date) AS doc_date,
           typeof(pages) AS pages, typeof(author) AS author, typeof(1.5) AS real_мән,
           typeof(x'00') AS blob_мән, typeof(NULL) AS null_мән
      FROM documents WHERE reg_number = 'СИЛ-2026/006'"""),
    "Сақтау кластары (typeof): INTEGER, TEXT, REAL, BLOB, NULL")

# 2. DATE типі жоқ: күн TEXT түрінде сақталып, date()/strftime() арқылы өңделеді
print_rows(cur.execute("""
    SELECT reg_number, doc_date, strftime('%Y', doc_date) AS жылы,
           strftime('%m', doc_date) AS айы, date(doc_date, '+5 years') AS сақтау_шегі
      FROM documents WHERE type_id = 1 ORDER BY doc_date DESC LIMIT 3"""),
    "Күнмен жұмыс: strftime() және date()")

# 3. Домен – атрибуттың рұқсат етілген мәндері (CHECK шектеуі)
print("\n▶ Домендер: шектеуден тыс мән енгізу әрекеттері")
for label, sql in [
        ("course ∈ [1; 4]", "INSERT INTO students (record_book, full_name, group_name, course) "
                            "VALUES ('777001', 'Тест', 'ЖИТ-25-1', 7)"),
        ("status ∈ {жоба, келісуде, …}", "UPDATE documents SET status = 'жойылды' WHERE id = 1")]:
    try:
        cur.execute(sql)
    except sqlite3.IntegrityError as err:
        print(f"  {label:<30} → {err}")
conn.rollback()

# 4. Кілттер: бастапқы, балама (UNIQUE) және сыртқы кілттер
print("\n▶ Кілттер:")
for table in ("documents", "students", "document_students"):
    pk = [c[1] for c in cur.execute(f"PRAGMA table_info({table})") if c[5]]
    uq = [conn.execute(f"PRAGMA index_info('{i[1]}')").fetchone()[2]
          for i in conn.execute(f"PRAGMA index_list({table})").fetchall() if i[2] and i[3] == 'u']
    fk = [f"{f[3]}→{f[2]}" for f in cur.execute(f"PRAGMA foreign_key_list({table})")]
    print(f"  {table:<18} PK: {', '.join(pk):<24} UNIQUE: {', '.join(uq) or '—':<20} FK: {', '.join(fk) or '—'}")

# 5. Байланыстар: 1:M (бөлімше → құжаттар) және M:N (құжат ↔ білім алушы)
print_rows(cur.execute("""
    SELECT dep.short_name AS бөлімше, COUNT(d.id) AS құжаттар
      FROM departments dep LEFT JOIN documents d ON d.department_id = dep.id
     GROUP BY dep.id"""), "1:M байланыс: бір бөлімшеде көп құжат")
m, n = cur.execute("SELECT COUNT(DISTINCT document_id), COUNT(DISTINCT student_id) "
                   "FROM document_students").fetchone()
print(f"\n▶ M:N байланыс document_students аралық кестесі арқылы: {m} құжат ↔ {n} білім алушы")

conn.close()
print("\n5-қадам аяқталды.")
