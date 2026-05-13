from docx import Document

doc = Document("Final_Project_Proposal_Approval_Form (3).docx")
print("Paragraphs:")
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f"P{i}: {p.text.strip()}")

print("\nTables:")
for i, table in enumerate(doc.tables):
    for j, row in enumerate(table.rows):
        for k, cell in enumerate(row.cells):
            if cell.text.strip():
                print(f"T{i} R{j} C{k}: {cell.text.strip()}")
