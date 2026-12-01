"""
4-қадам (4-апта, «Деректер моделдері»).

Бір деректер үш түрлі көрсетіледі:
  • иерархиялық модель – ағаш: бөлімше → құжат түрі → құжат;
  • реляциялық модель – кесте жолдары және кілттер;
  • объектілі-реляциялық тәсіл – бір құжат біртұтас объект (JSON) ретінде.
Иерархиялық модельдің шектеуі – «көпке-көп» байланысты көрсете алмауы.
"""
import json

from database import connect, print_rows

print("=" * 64)
print("4-ҚАДАМ (4-апта). ДЕРЕКТЕР МОДЕЛДЕРІ")
print("=" * 64)

conn = connect()

# 1. Иерархиялық көрініс: реляциялық кестелерден ағаш құрастыру
print("▶ Иерархиялық модель (ЖИТ кафедрасы, 2026-2027 оқу жылы):")
rows = conn.execute("""
    SELECT dep.short_name, t.name, d.reg_number
      FROM documents d
      JOIN document_types t ON t.id = d.type_id
      JOIN departments dep  ON dep.id = d.department_id
     WHERE dep.short_name = 'ЖИТ' AND d.academic_year = '2026-2027'
     ORDER BY t.name, d.reg_number""").fetchall()
print(f"  {rows[0][0]} (бөлімше – түбір)")
tree = {}
for _, type_name, reg in rows:
    tree.setdefault(type_name, []).append(reg)       # түйін → ұрпақтары
for type_name, regs in tree.items():
    print(f"   └─ {type_name}: {', '.join(regs)}")

# 2. Реляциялық модель: дәл осы деректер – кестенің жолдары
print_rows(conn.execute("""
    SELECT d.id, d.reg_number, d.type_id, d.department_id
      FROM documents d JOIN departments dep ON dep.id = d.department_id
     WHERE dep.short_name = 'ЖИТ' AND d.academic_year = '2026-2027' LIMIT 4"""),
    "Реляциялық модель: байланыс type_id, department_id кілттері арқылы")

# 3. Иерархияның шектеуі: бір білім алушы бірнеше құжатта («көпке-көп»)
name, n = conn.execute("""
    SELECT s.full_name, COUNT(*) FROM document_students ds
      JOIN students s ON s.id = ds.student_id
     GROUP BY s.id ORDER BY COUNT(*) DESC LIMIT 1""").fetchone()
print(f"\n▶ «{name}» {n} құжатта кездеседі: ағашта оның «ата-анасы» біреу ғана болуы керек,")
print("  сондықтан M:N байланысты иерархиялық модельде көрсету мүмкін емес.")

# 4. Объектілі-реляциялық тәсіл: құжат – ішкі тізімі бар біртұтас объект
obj = conn.execute("""
    SELECT json_object('reg_number', d.reg_number, 'type', t.name,
                       'students', (SELECT json_group_array(s.full_name)
                                      FROM document_students ds
                                      JOIN students s ON s.id = ds.student_id
                                     WHERE ds.document_id = d.id))
      FROM documents d JOIN document_types t ON t.id = d.type_id
     WHERE d.reg_number = 'БК-2026/002'""").fetchone()[0]
data = json.loads(obj)
print(f"\n▶ Объектілі-реляциялық көрініс (JSON, {len(data['students'])} білім алушының үшеуі):")
data["students"] = data["students"][:3]
print(json.dumps(data, ensure_ascii=False, indent=2))

conn.close()
print("\n4-қадам аяқталды.")
