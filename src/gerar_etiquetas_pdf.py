import os
import pandas as pd
import qrcode
from fpdf import FPDF

df = pd.read_excel("Enderecos_Caimbe.xlsx")

pdf = FPDF(orientation="P", unit="mm", format="A4")
pdf.set_auto_page_break(auto=False)

cols = 3
rows = 8
largura_celula = 63
altura_celula = 34
margem_x = 10
margem_y = 12

os.makedirs("temp_qr", exist_ok=True)

for idx, row in df.iterrows():
    if idx % (cols * rows) == 0:
        pdf.add_page()

    pos_pagina = idx % (cols * rows)
    col = pos_pagina % cols
    lin = pos_pagina // cols

    x = margem_x + col * largura_celula
    y = margem_y + lin * altura_celula

    endereco = str(row["ID_Endereco"])
    caminho_qr = f"temp_qr/{endereco}.png"

    qr = qrcode.QRCode(box_size=6, border=1)
    qr.add_data(endereco)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(caminho_qr)

    # Borda guia para recorte
    pdf.set_draw_color(180, 180, 180)
    pdf.rect(x, y, largura_celula, altura_celula)

    # Imagem do QR Code centralizada na etiqueta
    pdf.image(caminho_qr, x=x + 20.5, y=y + 2, w=22, h=22)

    # Texto legível abaixo do QR Code
    pdf.set_xy(x, y + 25)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(largura_celula, 6, endereco, align="C")

pdf.output("Etiquetas_QRCodes_Caimbe.pdf")
print("PDF gerado com sucesso: Etiquetas_QRCodes_Caimbe.pdf (248 etiquetas)")






