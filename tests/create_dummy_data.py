from reportlab.pdfgen import canvas
import pandas as pd
import os

def create_data():
    if not os.path.exists("test_data"):
        os.makedirs("test_data")

    # 1. Create PDF
    pdf_path = "test_data/sample.pdf"
    c = canvas.Canvas(pdf_path)

    # Page 1: Match
    c.drawString(100, 750, "Relatório Financeiro")
    c.drawString(100, 700, "Pagador: Cliente Exemplo Ltda")
    c.drawString(100, 680, "Valor: R$ 1.500,00")
    c.drawString(100, 660, "Data: 10/10/2023")
    c.showPage()

    # Page 2: No Match
    c.drawString(100, 750, "Outro Documento")
    c.drawString(100, 700, "Pagador: Desconhecido")
    c.showPage()

    c.save()

    # 2. Create Excel
    data = {
        "Pagador": ["Cliente Exemplo Ltda"],
        "Valor": ["1.500,00"],
        "Data": ["10/10/2023"]
    }
    df = pd.DataFrame(data)
    excel_path = "test_data/criteria.xlsx"
    df.to_excel(excel_path, index=False)

    return pdf_path, excel_path

if __name__ == "__main__":
    create_data()
