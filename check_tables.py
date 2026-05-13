from docx import Document

doc = Document("Final_Project_Proposal_Approval_Form (3).docx")

print("Table 1:")
for i, row in enumerate(doc.tables[1].rows):
    print(f"Row {i}:")
    for j, cell in enumerate(row.cells):
        print(f"  Cell {j}: '{cell.text.strip()}'")

print("Table 0:")
for i, row in enumerate(doc.tables[0].rows):
    print(f"Row {i}:")
    for j, cell in enumerate(row.cells):
        print(f"  Cell {j}: '{cell.text.strip()}'")

print("Table 3:")
for i, row in enumerate(doc.tables[3].rows):
    print(f"Row {i}:")
    for j, cell in enumerate(row.cells):
        print(f"  Cell {j}: '{cell.text.strip()}'")
