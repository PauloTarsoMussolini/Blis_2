"""Gera as guias e comprovantes FICTÍCIOS usados na demonstração.

Todos os dados são inventados, os CPFs e códigos são zeros e cada imagem traz a marca
"DOCUMENTO FICTÍCIO". Uso: python gerar_anexos.py <pasta_saida>
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTES = "C:/Windows/Fonts/"


def fonte(nome, tam):
    try:
        return ImageFont.truetype(FONTES + nome, tam)
    except OSError:
        return ImageFont.load_default(tam)


F_TIT = fonte("arialbd.ttf", 30)
F_SUB = fonte("arialbd.ttf", 20)
F_TXT = fonte("arial.ttf", 20)
F_VAL = fonte("arialbd.ttf", 34)
F_MARCA = fonte("arialbd.ttf", 64)
F_MONO = fonte("consola.ttf", 18)


def marca_dagua(img):
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.text((img.width / 2, img.height / 2), "DOCUMENTO FICTÍCIO", font=F_MARCA,
           fill=(200, 30, 30, 70), anchor="mm")
    camada = camada.rotate(18, center=(img.width / 2, img.height / 2))
    return Image.alpha_composite(img, camada)


def codigo_barras(d, x, y, w, h, semente):
    rnd = random.Random(semente)
    cx = x
    while cx < x + w:
        larg = rnd.choice([2, 2, 3, 4])
        if rnd.random() > 0.4:
            d.rectangle([cx, y, cx + larg - 1, y + h], fill="black")
        cx += larg + rnd.choice([1, 2])


def guia(caminho, titulo, linhas, vencimento, valor, semente):
    img = Image.new("RGBA", (960, 620), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 959, 64], fill=(40, 46, 140))
    d.text((24, 32), titulo, font=F_TIT, fill="white", anchor="lm")
    d.rectangle([12, 76, 947, 607], outline=(120, 120, 120), width=2)
    y = 100
    for rot, val in linhas:
        d.text((32, y), rot, font=F_SUB, fill=(90, 90, 90))
        d.text((300, y), val, font=F_TXT, fill="black")
        y += 38
    d.line([24, y + 6, 935, y + 6], fill=(180, 180, 180), width=2)
    d.text((32, y + 26), "Vencimento", font=F_SUB, fill=(90, 90, 90))
    d.text((32, y + 54), vencimento, font=F_VAL, fill="black")
    d.text((520, y + 26), "Valor a pagar", font=F_SUB, fill=(90, 90, 90))
    d.text((520, y + 54), valor, font=F_VAL, fill="black")
    d.text((32, 500), "00000.00000 00000.000000 00000.000000 0 00000000000000", font=F_MONO, fill="black")
    codigo_barras(d, 32, 530, 880, 56, semente)
    marca_dagua(img).convert("RGB").save(caminho, optimize=True)


def comprovante(caminho, linhas, valor, data, semente):
    img = Image.new("RGBA", (720, 760), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 719, 70], fill=(20, 110, 90))
    d.text((24, 35), "Banco Exemplo (fictício)", font=F_TIT, fill="white", anchor="lm")
    d.text((24, 100), "Comprovante de pagamento", font=F_SUB, fill="black")
    y = 150
    for rot, val in linhas:
        d.text((24, y), rot, font=F_SUB, fill=(90, 90, 90))
        d.text((24, y + 26), val, font=F_TXT, fill="black")
        y += 70
    d.text((24, y + 4), "Valor pago", font=F_SUB, fill=(90, 90, 90))
    d.text((24, y + 32), valor, font=F_VAL, fill="black")
    d.text((380, y + 4), "Data do pagamento", font=F_SUB, fill=(90, 90, 90))
    d.text((380, y + 32), data, font=F_VAL, fill="black")
    rnd = random.Random(semente)
    aut = "".join(rnd.choice("0") for _ in range(32))
    d.text((24, 700), "Autenticação: " + aut, font=F_MONO, fill=(90, 90, 90))
    marca_dagua(img).convert("RGB").save(caminho, optimize=True)


def main(saida):
    out = Path(saida)
    out.mkdir(parents=True, exist_ok=True)
    guia(out / "guia_itcmd.png", "Guia de recolhimento — ITCMD", [
        ("Órgão", "Fazenda Estadual Exemplo (fictícia)"),
        ("Contribuinte", "Ana Silva — CPF 000.000.000-00"),
        ("Referência", "Divórcio com partilha de bens — caso 2026-014"),
        ("Tributo", "ITCMD sobre excesso de meação"),
    ], "14/12/2026", "R$ 4.312,50", 1)
    guia(out / "guia_emolumentos.png", "Guia de emolumentos", [
        ("Emitente", "Cartório Exemplo — 2º Registro Civil (fictício)"),
        ("Ato", "Escritura pública de divórcio com partilha"),
        ("Partes", "Ana Silva e Bruno Souza"),
        ("Referência", "Caso 2026-014"),
    ], "16/12/2026", "R$ 3.950,00", 2)
    comprovante(out / "comprovante_itcmd_errado.png", [
        ("Pagamento de", "Guia de recolhimento — ITCMD"),
        ("Beneficiário", "Fazenda Estadual Exemplo (fictícia)"),
        ("Pagador", "Ana Silva"),
    ], "R$ 4.132,50", "11/12/2026", 3)
    comprovante(out / "comprovante_itcmd.png", [
        ("Pagamento de", "Guia de recolhimento — ITCMD"),
        ("Beneficiário", "Fazenda Estadual Exemplo (fictícia)"),
        ("Pagador", "Ana Silva"),
    ], "R$ 4.312,50", "11/12/2026", 4)
    comprovante(out / "comprovante_emolumentos.png", [
        ("Pagamento de", "Guia de emolumentos"),
        ("Beneficiário", "Cartório Exemplo — 2º Registro Civil (fictício)"),
        ("Pagador", "Bruno Souza"),
    ], "R$ 3.950,00", "14/12/2026", 5)
    print("anexos gerados em", out.resolve())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "anexos")
