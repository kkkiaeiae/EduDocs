"""
1-қадам (1-апта, «Деректер базасына кіріспе»).

Дәрістегі ұғымдар EduDocs мысалында: деректер базасы – өзара байланысқан
деректердің жиынтығы; деректер мен ақпараттың айырмасы; деректер базасын
құру; ДБ қолданушылары.
"""
from database import DB_PATH, build_database, connect, table_counts

print("=" * 64)
print("1-ҚАДАМ (1-апта). ДЕРЕКТЕР БАЗАСЫНА КІРІСПЕ")
print("=" * 64)

# 1. Деректер базасын құру: схема + бастапқы деректер бір файлға жазылады
build_database(overwrite=True)
print("Деректер базасы құрылды:", DB_PATH.name, f"({DB_PATH.stat().st_size} байт)")

conn = connect()

# 2. ДБ – өзара байланысқан деректердің жиынтығы: кестелер және жазбалар саны
print("\nДБ құрамы (кесте → жазбалар саны):")
for name, count in table_counts(conn):
    print(f"  {name:<20}{count:>4}")

# 3. Деректер және ақпарат: бір жазба өз бетінше – тек мәндер тізбегі
row = conn.execute("SELECT reg_number, doc_date, type_id, department_id, status "
                   "FROM documents WHERE reg_number = 'ВЕД-2025/001'").fetchone()
print("\nДеректер (бір жазба):", row)
info = conn.execute("""
    SELECT t.name || ' ' || d.reg_number || ', ' || dep.short_name || ', '
           || d.doc_date || ', мәртебесі: ' || d.status
      FROM documents d
      JOIN document_types t ON t.id = d.type_id
      JOIN departments dep  ON dep.id = d.department_id
     WHERE d.reg_number = 'ВЕД-2025/001'""").fetchone()[0]
print("Ақпарат (байланысқан кестелерден):", info)

# 4. ДБ қолданушылары: әкімші және қонақ (users кестесі)
print("\nДБ қолданушылары:")
for username, role, full_name in conn.execute("SELECT username, role, full_name FROM users"):
    rights = "барлық деректерді өзгерте алады" if role == "admin" else "тек бекітілген құжаттарды көреді"
    print(f"  {username:<8} {role:<8} {full_name or '':<22} – {rights}")

conn.close()
print("\n1-қадам аяқталды.")
