"""
7-қадам (7-апта, «Кестелерді нормалдау»).

Барлық деректер бір «журнал» кестесінде сақталса не болатыны көрсетіледі:
деректердің артықтығы, кірістіру, өңдеу және жою аномалиялары. Кейін кесте
1ҚФ → 2ҚФ → 3ҚФ бойынша EduDocs кестелеріне ыдыратылады.
Барлық тәжірибе уақытша (TEMP) кестелерде жүргізіледі – негізгі база өзгермейді.
"""
from database import connect, print_rows

print("=" * 64)
print("7-ҚАДАМ (7-апта). КЕСТЕЛЕРДІ НОРМАЛДАУ")
print("=" * 64)

conn = connect()
cur = conn.cursor()

# 0. Нормалданбаған кесте: бір ұяшықта бірнеше білім алушы (1ҚФ бұзылған)
cur.execute("CREATE TEMP TABLE journal_raw AS "
            "SELECT d.reg_number, dep.name AS department, d.title, "
            "       group_concat(s.full_name, ', ') AS students "
            "  FROM documents d JOIN departments dep ON dep.id = d.department_id "
            "  JOIN document_students ds ON ds.document_id = d.id "
            "  JOIN students s ON s.id = ds.student_id GROUP BY d.id")
print_rows(cur.execute("SELECT reg_number, students FROM journal_raw "
                       "WHERE reg_number = 'БК-2026/002'"),
           "Нормалданбаған: бір ұяшықта бірнеше мән")

# 1. 1ҚФ: әр ұяшықта бір мән – бір құжат пен бір білім алушыға бір жол
cur.execute("CREATE TEMP TABLE journal_1nf AS "
            "SELECT d.reg_number, dep.name AS department, d.title, s.record_book, s.full_name "
            "  FROM documents d JOIN departments dep ON dep.id = d.department_id "
            "  JOIN document_students ds ON ds.document_id = d.id "
            "  JOIN students s ON s.id = ds.student_id")
rows, distinct = cur.execute("SELECT COUNT(*), COUNT(DISTINCT reg_number) FROM journal_1nf").fetchone()
print(f"\n▶ 1ҚФ: {rows} жол, бірақ құжаттың атауы мен бөлімшесі {rows - distinct} рет артық қайталанады")

# Аномалиялар
print("\n▶ Аномалиялар (1ҚФ-тағы кестеде):")
cur.execute("UPDATE journal_1nf SET department = 'ЖИТ кафедрасы (жаңа атауы)' "
            "WHERE reg_number = 'БК-2026/002' AND record_book = '240301'")
names = cur.execute("SELECT COUNT(DISTINCT department) FROM journal_1nf "
                    "WHERE reg_number = 'БК-2026/002'").fetchone()[0]
print(f"  өңдеу: бір жолда ғана өзгертілді → бір құжатта {names} түрлі бөлімше атауы")
student, reg = cur.execute("SELECT full_name, MIN(reg_number) FROM journal_1nf "
                           "GROUP BY record_book HAVING COUNT(*) = 1 LIMIT 1").fetchone()
cur.execute("DELETE FROM journal_1nf WHERE reg_number = ?", (reg,))
left = cur.execute("SELECT COUNT(*) FROM journal_1nf WHERE full_name = ?", (student,)).fetchone()[0]
print(f"  жою: {reg} құжаты жойылғанда «{student}» туралы мәлімет те жоғалды (жол саны → {left})")
print("  кірістіру: әзірге ешбір құжатқа енбеген білім алушыны бұл кестеге енгізу мүмкін емес")

# 2ҚФ және 3ҚФ: ыдырату – EduDocs-тың өз кестелері
print("\n▶ 2ҚФ/3ҚФ: тәуелділіктер бойынша ыдырату")
print("  reg_number → title, type_id, department_id   ⇒ documents")
print("  department_id → name                        ⇒ departments")
print("  record_book → full_name, group_name          ⇒ students")
print("  (document_id, student_id) → note             ⇒ document_students")

# Ыдыратудан кейін ақпарат жоғалмайды: JOIN бастапқы журналды қайта береді
same = cur.execute("""
    SELECT COUNT(*) FROM (SELECT d.reg_number, s.record_book
                            FROM documents d
                            JOIN document_students ds ON ds.document_id = d.id
                            JOIN students s ON s.id = ds.student_id)""").fetchone()[0]
print(f"\n▶ JOIN арқылы қайта біріктіру: {same} жол = бастапқы 1ҚФ кестесіндегі {rows} жол")

conn.close()
print("\n7-қадам аяқталды.")
