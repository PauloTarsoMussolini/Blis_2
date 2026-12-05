"""Monta o vídeo de pitch da Minuta Certa: telas desenhadas, capturas reais da demo,
narração (build/audio, gerada por narrar.ps1) e legendas embutidas.

Uso:
  python fazer_video.py <pasta_video> previa   -> build/previa/*.png (um quadro por frase)
  python fazer_video.py <pasta_video> video    -> minuta_certa_pitch.mp4 e .srt
"""
import json, math, os, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 25
TAXA = 24000
INICIO, PAUSA, FIM_CENA, FIM_VIDEO, XFADE = 0.6, 0.35, 0.8, 2.8, 0.45

COR = dict(bg="#f3f4f8", ink="#15171f", mute="#5a5f6e", rule="#dcdfe7", band="#2a2f9e",
           cart="#3238b5", adv="#9a1f45", agt="#c2410c", ok="#1d7a52", amb="#9a6700",
           red="#c62828", white="#ffffff")
FD = "C:/Windows/Fonts/"
_fontes = {}


def fonte(nome, tam):
    chave = (nome, tam)
    if chave not in _fontes:
        arq = {"serif": "georgiab.ttf", "sans": "segoeui.ttf", "semi": "seguisb.ttf", "bold": "segoeuib.ttf"}[nome]
        _fontes[chave] = ImageFont.truetype(FD + arq, tam)
    return _fontes[chave]


def rgba(hexcor, a=255):
    h = hexcor.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def quebrar(d, texto, f, larg):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=f) <= larg or not atual:
            atual = t
        else:
            linhas.append(atual); atual = p
    if atual:
        linhas.append(atual)
    return linhas


def texto(d, xy, s, f, cor, larg=None, entre=1.18, ancora="la"):
    x, y = xy
    linhas = quebrar(d, s, f, larg) if larg else [s]
    alt = f.size * entre
    for i, l in enumerate(linhas):
        d.text((x, y + i * alt), l, font=f, fill=cor, anchor=ancora)
    return y + len(linhas) * alt


def camada():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- telas desenhadas
def caixa(d, r, cor_borda, fundo="#ffffff", raio=22, w=3):
    d.rounded_rectangle(r, raio, fill=fundo, outline=cor_borda, width=w)


def seta(d, a, b, cor, w=5, ponta=18, tracejada=False):
    (x0, y0), (x1, y1) = a, b
    ang = math.atan2(y1 - y0, x1 - x0)
    fim = (x1 - ponta * 0.8 * math.cos(ang), y1 - ponta * 0.8 * math.sin(ang))
    if tracejada:
        comp = math.hypot(fim[0] - x0, fim[1] - y0); n = int(comp // 22)
        for i in range(0, n, 2):
            p0 = (x0 + (fim[0] - x0) * i / n, y0 + (fim[1] - y0) * i / n)
            p1 = (x0 + (fim[0] - x0) * (i + 1) / n, y0 + (fim[1] - y0) * (i + 1) / n)
            d.line([p0, p1], fill=cor, width=w)
    else:
        d.line([(x0, y0), fim], fill=cor, width=w)
    pts = [(x1, y1),
           (x1 - ponta * math.cos(ang - 0.45), y1 - ponta * math.sin(ang - 0.45)),
           (x1 - ponta * math.cos(ang + 0.45), y1 - ponta * math.sin(ang + 0.45))]
    d.polygon(pts, fill=cor)


def kicker(d, s, cor, y=118):
    d.text((140, y), s, font=fonte("bold", 30), fill=cor)


def tela_problema():
    base = Image.new("RGBA", (W, H), rgba(COR["bg"]))
    d = ImageDraw.Draw(base)
    kicker(d, "O PROBLEMA", COR["agt"])
    # celular
    d.rounded_rectangle((1190, 90, 1690, 930), 56, fill="#15171f")
    d.rounded_rectangle((1210, 110, 1670, 910), 42, fill="#eef0f6")
    d.rounded_rectangle((1210, 110, 1670, 190), 42, fill=COR["band"])
    d.rectangle((1210, 150, 1670, 190), fill=COR["band"])
    d.text((1240, 132), "Cartório (conversa)", font=fonte("semi", 28), fill="white")
    camadas = []
    L = camada(); d = ImageDraw.Draw(L)
    texto(d, (140, 190), "Um divórcio em cartório parece simples.", fonte("serif", 74), COR["ink"], larg=920)
    camadas.append((("f", 0, 0.0), L))
    itens = [("15", "etapas, do orçamento à assinatura"), ("9", "documentos para conferir, só neste caso"),
             ("R$", "guias com data de vencimento")]
    for i, (n, s) in enumerate(itens):
        L = camada(); d = ImageDraw.Draw(L); y = 470 + i * 130
        d.text((140, y), n, font=fonte("serif", 72), fill=COR["band"])
        d.text((330, y + 20), s, font=fonte("sans", 40), fill=COR["ink"])
        camadas.append((("f", 1, 0.25 + i * 0.7), L))
    bolhas = [("c", "Bom dia, doutor. O orçamento é R$ 3.950,00."), ("a", "De acordo. Pode mandar a lista?"),
              ("c", "Certidão, RG, comprovantes, matrícula, IPTU, CRV…"), ("a", "Seguem os documentos."),
              ("c", "A CNH está ilegível."), ("c", "Pode seguir."), ("c", "Seguem as guias.")]
    y = 215
    for i, (q, s) in enumerate(bolhas):
        L = camada(); d = ImageDraw.Draw(L); f = fonte("sans", 25)
        linhas = quebrar(d, s, f, 300); h = 22 + len(linhas) * 31
        x0 = 1230 if q == "c" else 1330
        d.rounded_rectangle((x0, y, x0 + 320, y + h), 18, fill="white" if q == "c" else "#f6e7ec",
                            outline=COR["rule"], width=2)
        for j, l in enumerate(linhas):
            d.text((x0 + 16, y + 10 + j * 31), l, font=f, fill=COR["ink"])
        camadas.append((("t", 0.4 + i * 1.15), L))
        y += h + 16
    return base, camadas


def tela_dor():
    base = Image.new("RGBA", (W, H), rgba(COR["bg"]))
    d = ImageDraw.Draw(base)
    kicker(d, "ONDE DÁ ERRADO", COR["red"])
    texto(d, (140, 175), "Detalhes que atrasam a escritura", fonte("serif", 70), COR["ink"])
    cartoes = [(COR["amb"], "Mensagem curta, sem contexto", "“Pode seguir.” Aprovou os documentos ou a minuta?"),
               (COR["adv"], "Documento recusado", "CNH ilegível e IPTU do ano errado passam despercebidos."),
               (COR["red"], "Comprovante com valor errado", "R$ 4.132,50 pagos numa guia de R$ 4.312,50.")]
    camadas = []
    for i, (cor, t, s) in enumerate(cartoes):
        L = camada(); d = ImageDraw.Draw(L); y = 330 + i * 190
        d.rounded_rectangle((140, y, 1500, y + 160), 22, fill="white", outline=COR["rule"], width=2)
        d.rounded_rectangle((140, y, 158, y + 160), 9, fill=cor)
        d.ellipse((200, y + 45, 270, y + 115), fill=cor)
        d.text((235, y + 80), "!", font=fonte("bold", 48), fill="white", anchor="mm")
        d.text((310, y + 30), t, font=fonte("semi", 44), fill=COR["ink"])
        d.text((310, y + 92), s, font=fonte("sans", 34), fill=COR["mute"])
        camadas.append((("f", i, 0.0), L))
    return base, camadas


def tela_solucao():
    base = Image.new("RGBA", (W, H), rgba(COR["band"]))
    camadas = []
    L = camada(); d = ImageDraw.Draw(L)
    d.text((W // 2, 150), "Minuta Certa", font=fonte("serif", 120), fill="white", anchor="mm")
    d.text((W // 2, 245), "o agente de governança do divórcio extrajudicial", font=fonte("sans", 38),
           fill="#d9dcff", anchor="mm")
    camadas.append((("f", 0, 0.0), L))
    L = camada(); d = ImageDraw.Draw(L)
    caixa(d, (180, 360, 600, 500), "white", fundo="#ffffff")
    d.text((390, 430), "Cartório", font=fonte("semi", 48), fill=COR["cart"], anchor="mm")
    caixa(d, (1320, 360, 1740, 500), "white", fundo="#ffffff")
    d.text((1530, 430), "Advogado", font=fonte("semi", 48), fill=COR["adv"], anchor="mm")
    d.line((600, 430, 1320, 430), fill="white", width=5)
    d.text((960, 395), "conversa no WhatsApp", font=fonte("sans", 34), fill="white", anchor="mm")
    caixa(d, (700, 640, 1220, 790), COR["agt"], fundo="#fff4ec", w=5)
    d.text((960, 690), "Agente", font=fonte("semi", 46), fill=COR["agt"], anchor="mm")
    d.text((960, 745), "lê e organiza o caso", font=fonte("sans", 32), fill=COR["ink"], anchor="mm")
    seta(d, (960, 440), (960, 630), "white", w=5, tracejada=True)
    d.text((985, 535), "só lê", font=fonte("semi", 34), fill="white", anchor="lm")
    # nunca escreve ao cartório
    d.line((700, 700, 470, 510), fill="#ffb4b4", width=4)
    d.line((560, 580, 620, 640), fill="#ff6b6b", width=7); d.line((620, 580, 560, 640), fill="#ff6b6b", width=7)
    d.text((430, 640), "nunca escreve", font=fonte("semi", 32), fill="#ffd0d0", anchor="rm")
    d.text((430, 680), "ao cartório", font=fonte("semi", 32), fill="#ffd0d0", anchor="rm")
    camadas.append((("f", 1, 0.0), L))
    L = camada(); d = ImageDraw.Draw(L)
    seta(d, (1220, 715), (1500, 510), "#9ff0c8", w=6)
    d.text((1400, 660), "alertas e", font=fonte("semi", 34), fill="#c9ffe3", anchor="lm")
    d.text((1400, 700), "relatório 16h", font=fonte("semi", 34), fill="#c9ffe3", anchor="lm")
    d.text((W // 2, 880), "Checklist, guias, prazos e alertas: tudo num painel.", font=fonte("sans", 40),
           fill="white", anchor="mm")
    camadas.append((("f", 2, 0.0), L))
    return base, camadas


def tela_arquitetura():
    base = Image.new("RGBA", (W, H), rgba(COR["bg"]))
    d = ImageDraw.Draw(base)
    kicker(d, "COMO FUNCIONA", COR["band"])
    texto(d, (140, 175), "A IA lê. As regras decidem.", fonte("serif", 70), COR["ink"])
    caixas = [("Conversa no WhatsApp", "somente leitura", COR["cart"], 0),
              ("Agente de IA no Amazon Bedrock", "lê e classifica cada mensagem", COR["agt"], 0),
              ("Motor de regras", "decide etapa, prazo e alerta", COR["band"], 1),
              ("Painel e WhatsApp do advogado", "alertas e relatório 16h", COR["adv"], 1)]
    camadas = []
    x, larg, gap, y = 140, 365, 50, 380
    for i, (t, s, cor, k) in enumerate(caixas):
        L = camada(); d = ImageDraw.Draw(L); x0 = x + i * (larg + gap)
        caixa(d, (x0, y, x0 + larg, y + 230), cor, w=5)
        yy = texto(d, (x0 + 28, y + 30), t, fonte("semi", 38), cor, larg=larg - 56)
        texto(d, (x0 + 28, yy + 12), s, fonte("sans", 30), COR["ink"], larg=larg - 56)
        if i:
            seta(d, (x0 - gap + 4, y + 115), (x0 - 6, y + 115), COR["mute"], w=5, ponta=16)
        camadas.append((("f", k, 0.0 if i % 2 == 0 else 0.6), L))
    L = camada(); d = ImageDraw.Draw(L)
    d.rounded_rectangle((140, 660, 1780, 750), 18, fill="white", outline=COR["rule"], width=2)
    d.text((180, 705), "Linha do tempo auditável: cada mudança fica registrada com a mensagem que a causou.",
           font=fonte("sans", 34), fill=COR["ink"], anchor="lm")
    camadas.append((("f", 2, 0.0), L))
    L = camada(); d = ImageDraw.Draw(L)
    d.rounded_rectangle((110, 345, 1810, 780), 30, outline="#f29d38", width=4)
    d.rounded_rectangle((140, 800, 1780, 880), 18, fill="#232f3e")
    d.text((960, 840), "AWS  ·  CloudFront  ·  S3  ·  API Gateway  ·  Lambda  ·  Amazon Bedrock",
           font=fonte("semi", 36), fill="white", anchor="mm")
    camadas.append((("f", 3, 0.0), L))
    return base, camadas


def tela_fim():
    base = Image.new("RGBA", (W, H), rgba(COR["band"]))
    camadas = []
    for i, (s, y) in enumerate([("Menos prazo perdido.", 300), ("Mais escrituras assinadas.", 390)]):
        L = camada(); d = ImageDraw.Draw(L)
        d.text((W // 2, y), s, font=fonte("serif", 64), fill="white", anchor="mm")
        camadas.append((("f", i, 0.0), L))
    L = camada(); d = ImageDraw.Draw(L)
    d.text((W // 2, 590), "Minuta Certa", font=fonte("serif", 150), fill="white", anchor="mm")
    d.line((760, 690, 1160, 690), fill=COR["agt"], width=6)
    d.text((W // 2, 860), "Demonstração com caso fictício. O canal de WhatsApp foi simulado.",
           font=fonte("sans", 28), fill="#c8ccf5", anchor="mm")
    camadas.append((("f", 2, 0.0), L))
    return base, camadas


TELAS = {"card_problema": tela_problema, "card_dor": tela_dor, "card_solucao": tela_solucao,
         "card_arquitetura": tela_arquitetura, "card_fim": tela_fim}


# ---------------------------------------------------------------- legendas
def legenda(s):
    L = camada(); d = ImageDraw.Draw(L); f = fonte("semi", 40)
    linhas = quebrar(d, s, f, 1500)
    lh = 52; h = len(linhas) * lh + 30
    lw = max(d.textlength(l, font=f) for l in linhas) + 60
    y0 = H - 40 - h
    d.rounded_rectangle(((W - lw) / 2, y0, (W + lw) / 2, y0 + h), 16, fill=(10, 12, 20, 205))
    for i, l in enumerate(linhas):
        d.text((W / 2, y0 + 15 + i * lh + lh / 2), l, font=f, fill="white", anchor="mm")
    return L


# ---------------------------------------------------------------- montagem
class Cena:
    def __init__(self, cfg, pasta, t0):
        self.id, self.visual = cfg["id"], cfg["visual"]
        self.frases = [f if isinstance(f, dict) else {"texto": f} for f in cfg["frases"]]
        self.audio, t = [], INICIO
        for i, f in enumerate(self.frases):
            arq = os.path.join(pasta, "build", "audio", f"{self.id}_{i + 1}.wav")
            with wave.open(arq) as w:
                dur = w.getnframes() / w.getframerate(); dados = w.readframes(w.getnframes())
            f["ini"], f["fim"] = t, t + dur
            self.audio.append((t0 + t, dados))
            t += dur + PAUSA
        self.dur = t - PAUSA + (FIM_VIDEO if self.id == "c10" else FIM_CENA)
        self.t0 = t0
        for f in self.frases:
            f["leg"] = legenda(f["texto"])
        if self.visual == "captura":
            self.imgs = {}
            for f in self.frases:
                if f["img"] not in self.imgs:
                    self.imgs[f["img"]] = Image.open(os.path.join(pasta, "capturas", f["img"])).convert("RGB")
            self._fundo_captura()
        else:
            self.base, self.camadas = TELAS[self.visual]()

    def frase_em(self, t):
        k = 0
        for i, f in enumerate(self.frases):
            if t >= f["ini"] - 0.05:
                k = i
        return k

    def _fundo_captura(self):
        iw, ih = next(iter(self.imgs.values())).size
        self.jh = 811; self.jw = round(self.jh * iw / ih); self.jy = 72; self.jx = (W - self.jw) // 2
        b = Image.new("RGBA", (W, H), rgba("#e6e8f0"))
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((self.jx, self.jy + 10, self.jx + self.jw, self.jy + self.jh + 10), 18,
                                            fill=(20, 24, 40, 90))
        b = Image.alpha_composite(b, s.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(b)
        x = self.jx
        d.rounded_rectangle((x, 16, x + 560, 58), 21, fill=COR["ink"])
        d.ellipse((x + 20, 30, x + 34, 44), fill="#34d399")
        d.text((x + 46, 37), "Demo real · IA ao vivo no Amazon Bedrock", font=fonte("semi", 24), fill="white", anchor="lm")
        self.fundo = b
        m = Image.new("L", (self.jw, self.jh), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, self.jw - 1, self.jh - 1), 18, fill=255)
        self.mascara = m

    def _captura(self, t, k):
        f = self.frases[k]; img = self.imgs[f["img"]]
        # trecho contínuo com a mesma imagem: zoom cresce do início do trecho até o fim da cena/troca
        ini = k
        while ini > 0 and self.frases[ini - 1]["img"] == f["img"]:
            ini -= 1
        fim = k
        while fim + 1 < len(self.frases) and self.frases[fim + 1]["img"] == f["img"]:
            fim += 1
        ta = self.frases[ini]["ini"] - (INICIO if ini == 0 else PAUSA)
        tb = self.frases[fim]["fim"] + (FIM_CENA if fim == len(self.frases) - 1 else PAUSA)
        p = suave((t - ta) / max(0.1, tb - ta))
        iw, ih = img.size
        z = 1.0 + 0.16 * p
        cw, ch = iw / z, ih / z
        dx0, dy0, dx1, dy1 = f["destaque"]
        # foco: centro do destaque da frase atual, com transição suave a partir do anterior
        alvo = ((dx0 + dx1) / 2, (dy0 + dy1) / 2)
        if k > ini:
            a0 = self.frases[k - 1]["destaque"]; ant = ((a0[0] + a0[2]) / 2, (a0[1] + a0[3]) / 2)
            q = suave((t - f["ini"] + 0.2) / 0.9)
            alvo = (ant[0] + (alvo[0] - ant[0]) * q, ant[1] + (alvo[1] - ant[1]) * q)
        cx = iw / 2 + (alvo[0] - iw / 2) * p
        cy = ih / 2 + (alvo[1] - ih / 2) * p
        x0 = min(max(cx - cw / 2, 0), iw - cw); y0 = min(max(cy - ch / 2, 0), ih - ch)
        vista = img.resize((self.jw, self.jh), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
        sx, sy = self.jw / cw, self.jh / ch
        r = ((dx0 - x0) * sx - 8, (dy0 - y0) * sy - 8, (dx1 - x0) * sx + 8, (dy1 - y0) * sy + 8)
        a = suave((t - f["ini"] + 0.15) / 0.5)
        if a > 0:
            sombra = Image.new("L", (self.jw, self.jh), int(95 * a))
            ImageDraw.Draw(sombra).rounded_rectangle(r, 14, fill=0)
            vista = Image.composite(Image.new("RGBA", vista.size, (12, 14, 24, 255)), vista, sombra)
            dd = ImageDraw.Draw(vista)
            cor = rgba(f.get("cor", COR["agt"]), int(255 * a))
            dd.rounded_rectangle(r, 14, outline=cor, width=6)
        quadro = self.fundo.copy()
        quadro.paste(vista, (self.jx, self.jy), self.mascara)
        return quadro

    def quadro(self, t):
        k = self.frase_em(t)
        if self.visual == "captura":
            q = self._captura(t, k)
            f = self.frases[k]
            if k > 0 and self.frases[k - 1]["img"] != f["img"]:
                ta = f["ini"] - 0.25
                if t < ta + 0.45:
                    antes = self._captura(ta, k - 1)
                    q = Image.blend(antes, q, suave((t - ta) / 0.45))
        else:
            q = self.base.copy()
            for quando, L in self.camadas:
                if quando[0] == "f":
                    tf = self.frases[quando[1]]["ini"] + quando[2]
                else:
                    tf = quando[1]
                a = suave((t - tf + 0.1) / 0.5)
                if a >= 1:
                    q = Image.alpha_composite(q, L)
                elif a > 0:
                    L2 = L.copy(); L2.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
                    q = Image.alpha_composite(q, L2)
        # legenda da frase em curso
        f = self.frases[k]
        if f["ini"] - 0.1 <= t <= f["fim"] + 0.3:
            a = min(suave((t - f["ini"] + 0.1) / 0.15), suave((f["fim"] + 0.3 - t) / 0.15))
            L = f["leg"]
            if a < 1:
                L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
            q = Image.alpha_composite(q, L)
        return q.convert("RGB")


def montar(pasta):
    cfg = json.load(open(os.path.join(pasta, "narracao.json"), encoding="utf-8"))
    cenas, t = [], 0.0
    for c in cfg["cenas"]:
        cena = Cena(c, pasta, t); cenas.append(cena); t += cena.dur
    return cenas, t


def quadro_global(cenas, t, cache):
    for i, c in enumerate(cenas):
        if t < c.t0 + c.dur or i == len(cenas) - 1:
            q = c.quadro(t - c.t0)
            if i > 0 and t - c.t0 < XFADE:
                ant = cenas[i - 1]
                if i not in cache:
                    cache[i] = ant.quadro(ant.dur - 1 / FPS)
                q = Image.blend(cache[i], q, suave((t - c.t0) / XFADE))
            total = cenas[-1].t0 + cenas[-1].dur
            esc = min(suave(t / 0.6), suave((total - t) / 1.0))
            if esc < 1:
                q = Image.blend(Image.new("RGB", (W, H), "black"), q, esc)
            return q


def escrever_audio(cenas, total, arq):
    buf = bytearray(int(total * TAXA) * 2)
    for c in cenas:
        for t, dados in c.audio:
            p = int(t * TAXA) * 2
            buf[p:p + len(dados)] = dados[:len(buf) - p]
    with wave.open(arq, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(TAXA); w.writeframes(bytes(buf))


def hms(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    pasta, modo = sys.argv[1], sys.argv[2]
    cenas, total = montar(pasta)
    build = os.path.join(pasta, "build")
    print(f"duração total: {total:.1f} s, {len(cenas)} cenas")
    if modo == "previa":
        out = os.path.join(build, "previa"); os.makedirs(out, exist_ok=True)
        cache = {}
        for c in cenas:
            for i, f in enumerate(c.frases):
                tt = c.t0 + (f["ini"] + f["fim"]) / 2
                quadro_global(cenas, tt, cache).save(os.path.join(out, f"{c.id}_{i + 1}.png"))
        print("prévia em", out)
        return
    audio = os.path.join(build, "narracao.wav")
    escrever_audio(cenas, total, audio)
    os.makedirs(os.path.join(pasta, "legenda_separada"), exist_ok=True)
    with open(os.path.join(pasta, "legenda_separada", "legenda_pitch.srt"), "w", encoding="utf-8") as srt:
        n = 0
        for c in cenas:
            for f in c.frases:
                n += 1
                srt.write(f"{n}\n{hms(c.t0 + f['ini'])} --> {hms(c.t0 + f['fim'] + 0.3)}\n{f['texto']}\n\n")
    ffmpeg = sys.argv[3]
    saida = os.path.join(pasta, "minuta_certa_pitch.mp4")
    proc = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
                             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", saida],
                            stdin=subprocess.PIPE)
    cache = {}
    n = int(total * FPS)
    for i in range(n):
        proc.stdin.write(quadro_global(cenas, i / FPS, cache).tobytes())
        if i % (FPS * 10) == 0:
            print(f"{i / FPS:.0f}/{total:.0f} s", flush=True)
    proc.stdin.close(); proc.wait()
    print("vídeo:", saida, "código", proc.returncode)


if __name__ == "__main__":
    main()
