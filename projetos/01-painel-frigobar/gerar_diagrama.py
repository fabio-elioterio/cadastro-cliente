#!/usr/bin/env python3
"""Gera o diagrama elétrico do painel de comando do frigobar (HTML/SVG -> PDF A4).

Uso: python3 gerar_diagrama.py    (variável CHROMIUM aponta para o navegador)
"""
import os, pathlib, subprocess, tempfile

AQUI = pathlib.Path(__file__).resolve().parent
PDF = AQUI / "painel-frigobar-diagrama.pdf"
CHROMIUM = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium")
REV, DATA, TOTAL = "0", "25/12/2026", 4


class Folha:
    """Primitivas e símbolos IEC. Unidade: mm. Contatos verticais têm 14 mm."""

    def __init__(self):
        self.s = []

    def fio(self, *p, c="#111", w=.45, d=""):
        pts = " ".join(f"{x},{y}" for x, y in p)
        self.s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}"/>')

    def tracejado(self, *p, c="#555"):
        self.fio(*p, c=c, w=.25, d="1.6 1")

    def pe(self, *p):
        self.fio(*p, c="#1a8a3a", w=.6, d="3 1")

    def ret(self, x, y, w, h, fill="none", c="#111", sw=.4, d="", r=0):
        self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{d}"/>')

    def circ(self, x, y, r, fill="none", c="#111", sw=.4):
        self.s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')

    def arco(self, d, w=.45):
        self.s.append(f'<path d="{d}" fill="none" stroke="#111" stroke-width="{w}"/>')

    def t(self, x, y, txt, s=3, a="start", b=False, c="#111"):
        self.s.append(f'<text x="{x}" y="{y}" font-size="{s}" text-anchor="{a}" font-weight="{700 if b else 400}" fill="{c}">{txt}</text>')

    def no(self, x, y):
        self.circ(x, y, .8, fill="#111", sw=0)

    def num(self, x, y, n):
        """Número do fio."""
        self.t(x, y, n, 2.7, b=True, c="#b3261e")

    def tag(self, x, y, nome, *linhas, a="end"):
        self.t(x, y, nome, 4, a, True)
        for i, l in enumerate(linhas):
            self.t(x, y + 3.8 + i * 3.3, l, 2.6, a, c="#444")

    def borne(self, x, y, nome, a="start", dx=2.4):
        self.circ(x, y, 1.3, fill="#fff")
        self.t(x + (dx if a == "start" else -dx), y + 1, nome, 2.7, a)

    def contato(self, x, y, t1="", t2="", tipo=""):
        """NA vertical: fixo em cima, lâmina articulada embaixo."""
        self.fio((x, y), (x, y + 4)); self.fio((x, y + 14), (x, y + 10), (x - 4, y + 3.6))
        if tipo == "contator":
            self.arco(f"M{x},{y+4} a1.1,1.1 0 0 1 0,-2.2")
        if tipo in ("disjuntor", "seccionador"):
            k = 1.1
            if tipo == "disjuntor":
                self.fio((x-k, y+4-k), (x+k, y+4+k)); self.fio((x-k, y+4+k), (x+k, y+4-k))
            else:
                self.fio((x-1.4, y+4), (x+1.4, y+4))
        if t1: self.t(x + 1.6, y + 2.6, t1, 2.4, c="#444")
        if t2: self.t(x + 1.6, y + 13.2, t2, 2.4, c="#444")

    def lampada(self, x, y, r=4):
        self.circ(x, y, r, fill="#fff"); k = r * .707
        self.fio((x-k, y-k), (x+k, y+k)); self.fio((x-k, y+k), (x+k, y-k))

    def bobina(self, x, y):
        self.ret(x-6, y, 12, 7, fill="#fff")
        self.t(x+1.4, y-1, "A1", 2.4, c="#444"); self.t(x+1.4, y+9.6, "A2", 2.4, c="#444")

    def enrolamento(self, x, y, n=4, r=2):
        self.arco(f"M{x},{y}" + f" a{r},{r} 0 0 1 0,{2*r}" * n)

    def terra(self, x, y):
        for i, w in enumerate((3.2, 2, .9)):
            self.fio((x-w, y+i*1.1), (x+w, y+i*1.1), c="#1a8a3a", w=.55)


def pagina(f, n, titulo, html=""):
    f.ret(8, 8, 281, 194, sw=.6)
    f.ret(8, 185, 281, 17, sw=.6)
    for x in (120, 205, 247):
        f.fio((x, 185), (x, 202))
    f.t(11, 191, "PAINEL DE COMANDO – FRIGOBAR", 4, b=True)
    f.t(11, 197.5, "Monofásico 127 V ou 220 V – 60 Hz", 3, c="#444")
    f.t(123, 191, titulo, 4, b=True)
    f.t(123, 197.5, "Símbolos conforme IEC 60617", 3, c="#444")
    f.t(208, 191, "PRELIMINAR", 4, b=True, c="#b3261e")
    f.t(208, 197.5, "Conferir antes de montar", 2.8, c="#444")
    f.t(250, 191, f"Folha {n} / {TOTAL}", 4, b=True)
    f.t(250, 197.5, f"Rev. {REV} – {DATA}", 3, c="#444")
    return f'<section><svg viewBox="0 0 297 210">{"".join(f.s)}</svg>{html}</section>'


def bloco(x, y, w, html):
    return f'<div class="b" style="left:{x}mm;top:{y}mm;width:{w}mm">{html}</div>'


# ---------------------------------------------------------------- folha 1
def forca():
    f = Folha(); L, N, P = 64, 84, 106
    f.t(L, 15, "L1", 3.4, "middle", True); f.t(N, 15, "N / L2", 3.4, "middle", True)
    f.t(P, 15, "PE", 3.4, "middle", True, "#1a8a3a")
    f.tag(48, 18, "X1", "Entrada da rede")
    f.fio((L, 16.5), (L, 28)); f.fio((N, 16.5), (N, 28))
    f.pe((P, 16.5), (P, 153), (74.5, 153))
    for x, n in ((L, "1"), (N, "2"), (P, "3")):
        f.borne(x, 20, n)
    f.num(L+1.5, 27, "1"); f.num(N+1.5, 27, "2")
    # Q1
    f.contato(L, 28, "1", "2", "disjuntor"); f.contato(N, 28, "3", "4", "disjuntor")
    f.tracejado((L-2, 35), (N-2, 35))
    f.tag(48, 33, "Q1", "Disjuntor geral", "2P – C10 A")
    for x in (L, N):   # disparadores térmico e magnético
        f.ret(x-1.5, 42, 3, 2.4, fill="#fff"); f.ret(x-1.5, 44.4, 3, 2.4, fill="#fff")
        f.arco(f"M{x-.9},{43.7} h.5 v-1 h.8 v1 h.5", .25); f.t(x, 46.6, "I&gt;", 2, "middle")
        f.fio((x, 46.8), (x, 54))
    f.num(L+1.5, 52, "3"); f.num(N+1.5, 52, "4")
    # F1 (DR)
    f.contato(L, 54, "1", "2", "seccionador"); f.contato(N, 54, "3", "4", "seccionador")
    f.fio((L, 68), (L, 90)); f.fio((N, 68), (N, 90))
    f.s.append(f'<ellipse cx="{(L+N)/2}" cy="72" rx="14" ry="2" fill="none" stroke="#111" stroke-width=".4"/>')
    f.ret(L-20, 59, 9, 5.5, fill="#fff"); f.t(L-15.5, 62.9, "IΔn", 2.7, "middle")
    f.fio((L-15.5, 64.5), (L-15.5, 72), ((L+N)/2-14, 72), w=.3)
    f.tracejado((L-11, 61.5), (N-2, 61.5))
    f.tag(40, 59, "F1", "Interruptor DR", "2P – 25 A", "30 mA tipo A")
    # derivação do comando
    f.no(L, 79); f.no(N, 84)
    f.fio((L, 79), (116, 79)); f.fio((N, 84), (116, 84))
    for y, n in ((79, "5"), (84, "6")):
        f.s.append(f'<path d="M116,{y-1.2} l3,1.2 l-3,1.2 z" fill="#111"/>')
        f.num(110, y-1, n)
    f.t(121, 80, "Q2:1", 2.8); f.t(121, 85, "Q2:3", 2.8)
    f.t(121, 89.5, "comando – folha 2", 2.6, c="#444")
    f.num(L-4, 77, "5"); f.num(N+1.5, 77.5, "6")
    # K1
    f.contato(L, 90, "1", "2", "contator"); f.contato(N, 90, "3", "4", "contator")
    f.tracejado((L-2, 97), (N-2, 97))
    f.tag(48, 95, "K1", "Contator do compressor", "9 A AC-3 (bobina: folha 2)")
    f.fio((L, 104), (L, 124)); f.fio((N, 104), (N, 176), (69, 176))
    f.num(L+1.5, 108, "7"); f.num(N+1.5, 108, "8")
    f.tag(48, 112, "X2", "Saída para o frigobar")
    for x, n in ((L, "1"), (N, "2"), (P, "3")):
        f.borne(x, 113, n)
    # frigobar
    f.ret(11, 119, 103, 63, c="#1565c0", sw=.35, d="3 1.5")
    f.t(13, 123.5, "NO FRIGOBAR (original)", 2.7, b=True, c="#1565c0")
    f.ret(L-3, 124, 6, 8, fill="#fff")
    f.arco(f"M{L},{124} v2 h-1.8 v4 h1.8 v2")
    f.tag(56, 129, "F2", "Protetor térmico do compressor")
    f.fio((L, 132), (L, 141)); f.no(L, 141)
    f.circ(60, 153, 14.5)
    f.fio((51, 145), (51, 141), (69, 141), (69, 145)); f.t(L+1.5, 139.6, "C", 2.7, b=True)
    f.enrolamento(51, 145); f.enrolamento(69, 145)
    f.t(54.3, 154, "aux.", 2.4, c="#444"); f.t(67.5, 154, "princ.", 2.4, "end", c="#444")
    f.fio((51, 161), (51, 176), (56, 176)); f.fio((69, 161), (69, 176), (64, 176)); f.no(69, 176)
    f.t(48.5, 171, "P", 2.7, b=True); f.t(71, 171, "M", 2.7, b=True)
    f.ret(56, 173.5, 8, 5, fill="#fff"); f.fio((55, 180), (58, 180), (65, 172)); f.t(66, 181, "+θ", 2.6)
    f.tag(42, 151, "M1", "Compressor hermético", "1~  1/10 a 1/6 cv")
    f.tag(42, 173, "K2", "Partida por PTC", a="end")
    f.no(P, 135); f.pe((P, 135), (P-7, 135)); f.terra(P-7, 135); f.t(P-12, 141.5, "carcaça", 2.5, c="#1a8a3a")
    dados = """<h2>Dados considerados</h2><table>
<tr><td>Rede</td><td>127 V (L1+N) ou 220 V (L1+N ou L1+L2), 60 Hz</td></tr>
<tr><td>Compressor</td><td>até 1/6 cv – cerca de 2 A em 127 V ou 1 A em 220 V<br><b>conferir na placa</b></td></tr>
<tr><td>Cabo de alimentação</td><td>2 × 2,5 mm² + PE 2,5 mm²</td></tr>
<tr><td>Cabo até o frigobar</td><td>PP 5 × 1,5 mm² (compressor, luz e PE)<br>sonda em cabo separado</td></tr></table>
<h2>Quem protege o quê</h2><table>
<tr><td>Q1</td><td>Curto-circuito e sobrecarga dos <b>cabos</b>. Não protege o motor contra sobrecarga.</td></tr>
<tr><td>F1</td><td>Pessoas: desliga quando há fuga à terra (sensibilidade 30 mA).</td></tr>
<tr><td>F2</td><td>O <b>compressor</b> contra sobrecarga e aquecimento. Nunca eliminar.</td></tr></table>
<h2>Leitura do desenho</h2>
<p><i class="n">5</i> número do fio, para anilhar nas duas pontas.<br>
<i class="g">- - -</i> condutor de proteção (verde-amarelo).<br>
<i class="z">- - -</i> o que fica dentro do frigobar.</p>
<p>Q1 e K1 cortam os <b>dois</b> condutores. Por isso o mesmo desenho serve para fase-neutro e para fase-fase.</p>"""
    return pagina(f, 1, "DIAGRAMA DE FORÇA", bloco(158, 14, 124, dados))


# ---------------------------------------------------------------- folha 2
def comando():
    f = Folha(); T, S, B = 48, 72, 165
    xl, xn = 44, 28
    f.t(20, 14, "da folha 1 (após F1)", 2.7, c="#444")
    for x, n in ((xn, "6"), (xl, "5")):
        f.fio((x, 16), (x, 24)); f.num(x+1.5, 20, n)
    f.contato(xn, 24, "3", "4", "disjuntor"); f.contato(xl, 24, "1", "2", "disjuntor")
    f.tracejado((xn-2, 31), (xl-2, 31))
    f.tag(50, 29, "Q2", "Disjuntor do comando", "2P – C2 A", a="start")
    f.fio((xn, 38), (xn, B), (252, B)); f.fio((xl, 38), (xl, T), (94, T))
    f.num(xl+3, T-1.2, "11"); f.num(xn+1.5, 60, "12"); f.num(245, B-1.2, "12")
    # 1 – H1
    x = 62; f.no(x, T); f.no(x, B)
    f.fio((x, T), (x, 136)); f.lampada(x, 140); f.fio((x, 144), (x, B))
    f.tag(x-5.5, 138, "H1", "branco")
    # S1
    x = 94; f.contato(x, T, "13", "14"); f.fio((x, 62), (x, S), (240, S)); f.num(x+3, S-1.2, "13")
    f.tracejado((x-2, 55), (x-9, 55)); f.fio((x-9, 53), (x-9, 57)); f.fio((x-9, 53), (x-7.5, 53)); f.fio((x-9, 57), (x-10.5, 57))
    f.tag(x+7, 54, "S1", "Chave 0 – 1 (desliga / liga)", a="start")
    # A1
    f.ret(94, 88, 72, 38, fill="#f3f6fb")
    f.tag(112, 104, "A1", "Controlador digital", "de temperatura", a="start")
    x = 102; f.no(x, S); f.no(x, B)
    f.fio((x, S), (x, 88)); f.fio((x, 126), (x, B))
    f.t(x, 92, "L", 2.8, "middle", True); f.t(x, 124.6, "N", 2.8, "middle", True)
    # sonda
    f.t(125, 124.6, "SONDA", 2.6, "middle", True)
    for x, b, n in ((119, "6", "21"), (131, "7", "22")):
        f.fio((x, 126), (x, 150), (125, 150)); f.borne(x, 136, f"X2:{b}", dx=2)
        f.num(x+1.2, 131.5, n)
    f.ret(121, 147.5, 8, 5, fill="#fff"); f.fio((120, 154), (123, 154), (130, 146))
    f.t(130.5, 155.5, "−θ", 2.6); f.tag(118, 151, "B1", "sonda NTC", "(no frigobar)", a="end")
    # saída + K1
    x = 156; f.no(x, S); f.no(x, B)
    f.fio((x, S), (x, 96)); f.contato(x, 96); f.fio((x, 110), (x, 140))
    f.t(x+2, 92, "C", 2.8, b=True); f.t(x+2, 124.6, "NA", 2.8, b=True)
    f.num(x+1.5, 133, "14"); f.bobina(x, 140); f.fio((x, 147), (x, B))
    f.tag(x+8, 142, "K1", "1-2, 3-4: fl. 1", "13-14: col. 4", a="start")
    # 4 – H2
    x = 202; f.no(x, S); f.no(x, B)
    f.fio((x, S), (x, 92)); f.contato(x, 92, "13", "14", "contator"); f.fio((x, 106), (x, 136))
    f.tag(x-6, 98, "K1"); f.num(x+1.5, 122, "15")
    f.lampada(x, 140); f.fio((x, 144), (x, B)); f.tag(x+6, 139, "H2", "verde", a="start")
    # 5 – luz interna
    x = 240; f.no(x, B)
    f.fio((x, S), (x, 98)); f.borne(x, 82, "X2:4"); f.contato(x, 98)
    f.fio((x-2, 105), (x-6, 105), w=.3); f.arco(f"M{x-6},103 l-2.5,2 l2.5,2 z", .35)
    f.fio((x, 112), (x, 126)); f.lampada(x, 130); f.fio((x, 134), (x, B)); f.borne(x, 155, "X2:5")
    f.num(x+1.5, 119, "16")
    f.ret(224, 90, 58, 58, c="#1565c0", sw=.35, d="3 1.5"); f.t(243, 94.5, "NO FRIGOBAR (original)", 2.7, b=True, c="#1565c0")
    f.tag(x+6, 104, "S2", "interruptor da porta", "(fecha com porta aberta)", a="start")
    f.tag(x+6, 129, "E1", "lâmpada interna", a="start")
    # colunas
    for x, n, a, b in ((62, 1, "Painel", "energizado"), (102, 2, "Alimentação", "do controlador"),
                       (156, 3, "Liga o", "compressor"), (202, 4, "Compressor", "ligado"), (240, 5, "Luz", "interna")):
        f.circ(x, 171, 2.4); f.t(x, 172.1, n, 3, "middle", True)
        f.t(x, 177.3, a, 2.8, "middle"); f.t(x, 180.8, b, 2.8, "middle")
    seq = """<h2>Sequência de funcionamento</h2>
<ol><li>Com Q1, F1 e Q2 ligados, H1 acende.</li>
<li>S1 em “1” alimenta o controlador A1.</li>
<li>Temperatura acima do ajuste: A1 fecha C–NA, K1 liga o compressor e H2 acende.</li>
<li>Atingido o ajuste, A1 abre e o compressor para. Só religa após 5 min (retardo do A1).</li>
<li>A luz interna acende ao abrir a porta, com S1 em “1”.</li></ol>"""
    return pagina(f, 2, "DIAGRAMA DE COMANDO", bloco(158, 11, 126, seq))


# ---------------------------------------------------------------- folha 3
def montagem():
    f = Folha()
    f.t(14, 17, "Porta (vista externa)", 3.6, b=True); f.t(76, 17, "Placa de montagem (vista interna)", 3.6, b=True)
    f.ret(14, 21, 54, 100, fill="#f6f6f4", sw=.6, r=1.5)
    f.ret(24, 32, 34, 17, fill="#dfe5ee"); f.ret(28, 35.5, 18, 10, fill="#222"); f.t(37, 42.7, "4.0", 6, "middle", True, "#ff5a4d")
    f.t(52, 42, "A1", 3.4, "middle", True)
    for x, c, n, l in ((29, "#fff", "H1", "Energizado"), (53, "#7fd48f", "H2", "Compressor")):
        f.circ(x, 64, 4, fill=c); f.t(x, 73, n, 3.4, "middle", True); f.t(x, 77, l, 2.6, "middle")
    f.circ(41, 93, 6, fill="#fff"); f.fio((41, 97), (41, 89), w=1.4); f.t(33, 90, "0", 3, "middle"); f.t(49, 90, "1", 3, "middle")
    f.t(41, 105, "S1", 3.4, "middle", True); f.t(41, 109, "Desliga / Liga", 2.6, "middle")
    f.ret(76, 21, 76, 100, fill="#f6f6f4", sw=.6)
    f.ret(80, 40, 68, 5, fill="#cfd4da", sw=.25); f.ret(80, 92, 68, 4, fill="#cfd4da", sw=.25)
    for x, w, n, l in ((81, 14, "Q1", "2P C10"), (96, 14, "F1", "DR 30 mA"), (111, 14, "Q2", "2P C2"), (129, 17, "K1", "9 A")):
        f.ret(x, 29, w, 27, fill="#fff"); f.t(x+w/2, 42, n, 3.8, "middle", True); f.t(x+w/2, 47, l, 2.5, "middle", c="#444")
    f.ret(79, 63, 70, 8, fill="#e7e7e7", sw=.25); f.t(114, 68, "canaleta", 2.6, "middle", c="#555")
    for i in range(3):
        f.ret(81+i*6, 85, 6, 18, fill="#cfe8d4" if i == 2 else "#fff"); f.t(84+i*6, 95, i+1, 3, "middle")
    for i in range(7):
        gap = 4 if i > 4 else 0
        f.ret(103+i*6+gap, 85, 6, 18, fill="#cfe8d4" if i == 2 else "#fff"); f.t(106+i*6+gap, 95, i+1, 3, "middle")
    f.t(90, 82.5, "X1", 3.4, "middle", True); f.t(118, 82.5, "X2", 3.4, "middle", True); f.t(143, 82.5, "sonda", 2.6, "middle", c="#444")
    f.t(90, 108, "rede", 2.6, "middle", c="#444"); f.t(121, 108, "frigobar", 2.6, "middle", c="#444")
    f.t(114, 117, "Sem escala – posições de referência", 2.6, "middle", c="#444")
    bornes = """<h2>Régua de bornes</h2><table class="g">
<tr><th>Borne</th><th>Fio</th><th>Vem de</th><th>Vai para</th></tr>
<tr><td>X1:1</td><td>1</td><td>Rede L1</td><td>Q1:1</td></tr>
<tr><td>X1:2</td><td>2</td><td>Rede N ou L2</td><td>Q1:3</td></tr>
<tr><td>X1:3</td><td>PE</td><td>Terra da instalação</td><td>X2:3, placa e porta</td></tr>
<tr><td>X2:1</td><td>7</td><td>K1:2</td><td>F2 → C do compressor</td></tr>
<tr><td>X2:2</td><td>8</td><td>K1:4</td><td>M do compressor e PTC</td></tr>
<tr><td>X2:3</td><td>PE</td><td>X1:3</td><td>Carcaça e compressor</td></tr>
<tr><td>X2:4</td><td>13</td><td>S1:14</td><td>Interruptor da porta S2</td></tr>
<tr><td>X2:5</td><td>12</td><td>Q2:4</td><td>Lâmpada interna E1</td></tr>
<tr><td>X2:6</td><td>21</td><td>A1 sonda</td><td>B1</td></tr>
<tr><td>X2:7</td><td>22</td><td>A1 sonda</td><td>B1</td></tr></table>"""
    fios = """<h2>Lista de fios internos</h2><table class="g">
<tr><th>Fio</th><th>Ligação</th><th>Seção</th></tr>
<tr><td>1 / 2</td><td>X1:1 – Q1:1 &nbsp;/&nbsp; X1:2 – Q1:3</td><td>2,5 mm²</td></tr>
<tr><td>3 / 4</td><td>Q1:2 – F1:1 &nbsp;/&nbsp; Q1:4 – F1:3</td><td>2,5 mm²</td></tr>
<tr><td>5 / 6</td><td>F1:2 – K1:1 – Q2:1 &nbsp;/&nbsp; F1:4 – K1:3 – Q2:3</td><td>2,5 mm²</td></tr>
<tr><td>7 / 8</td><td>K1:2 – X2:1 &nbsp;/&nbsp; K1:4 – X2:2</td><td>2,5 mm²</td></tr></table>"""
    fios2 = """<h2>&nbsp;</h2><table class="g">
<tr><th>Fio</th><th>Ligação</th><th>Seção</th></tr>
<tr><td>11</td><td>Q2:2 – H1 – S1:13</td><td>1,0 mm²</td></tr>
<tr><td>12</td><td>Q2:4 – H1 – A1:N – K1:A2 – H2 – X2:5</td><td>1,0 mm²</td></tr>
<tr><td>13</td><td>S1:14 – A1:L – A1:C – K1:13 – X2:4</td><td>1,0 mm²</td></tr>
<tr><td>14 / 15</td><td>A1:NA – K1:A1 &nbsp;/&nbsp; K1:14 – H2</td><td>1,0 mm²</td></tr></table>"""
    return pagina(f, 3, "MONTAGEM E BORNES", bloco(160, 12, 124, bornes) + bloco(14, 128, 130, fios) + bloco(150, 128, 134, fios2))


# ---------------------------------------------------------------- folha 4
def materiais():
    f = Folha()
    lista = """<h2>Lista de materiais</h2><table class="g">
<tr><th>Tag</th><th style="width:15mm">Qtd.</th><th>Descrição</th></tr>
<tr><td>Q1</td><td>1</td><td>Minidisjuntor 2P, curva C, 10 A</td></tr>
<tr><td>F1</td><td>1</td><td>Interruptor diferencial (DR) 2P, 25 A, 30 mA, tipo A</td></tr>
<tr><td>Q2</td><td>1</td><td>Minidisjuntor 2P, curva C, 2 A</td></tr>
<tr><td>K1</td><td>1</td><td>Contator 9 A AC-3, 1 NA auxiliar, bobina na tensão da rede *</td></tr>
<tr><td>A1</td><td>1</td><td>Controlador digital para refrigeração, saída a relé, com retardo de compressor *</td></tr>
<tr><td>B1</td><td>1</td><td>Sonda NTC compatível com o controlador</td></tr>
<tr><td>S1</td><td>1</td><td>Chave seletora 22 mm, 2 posições fixas, 1 NA</td></tr>
<tr><td>H1 / H2</td><td>1 + 1</td><td>Sinaleiro LED 22 mm, branco / verde *</td></tr>
<tr><td>X1 / X2</td><td>8 + 2</td><td>Borne de passagem 2,5 mm² / borne terra 2,5 mm²</td></tr>
<tr><td>–</td><td>1</td><td>Quadro metálico de sobrepor com placa, aprox. 400 × 300 × 200 mm, IP54</td></tr>
<tr><td>–</td><td>–</td><td>Trilho DIN, canaleta, anilhas, terminais, prensa-cabos e cordoalha para a porta</td></tr></table>
<p><b>*</b> Comprar na tensão da rede: 127 V <b>ou</b> 220 V.<br>F2, K2, M1, S2 e E1 já existem no frigobar.</p>
<h2>Ajustes iniciais do controlador</h2><table class="g">
<tr><td>Temperatura desejada</td><td>4 °C</td></tr><tr><td>Diferencial (histerese)</td><td>3 °C – liga em 7 °C, desliga em 4 °C</td></tr>
<tr><td>Retardo mínimo do compressor</td><td>5 min, também ao energizar</td></tr><tr><td>Modo</td><td>Refrigeração</td></tr></table>"""
    notas = """<h2>Notas de montagem</h2><ol>
<li><b>Tensão:</b> confirmar na placa do frigobar antes de comprar e de ligar.</li>
<li><b>Termostato original:</b> retirar do circuito, pois quem comanda agora é A1. F2 e K2 permanecem.</li>
<li><b>Luz interna:</b> separar da alimentação do compressor. Ela usa os bornes X2:4 e X2:5.</li>
<li><b>Controlador:</b> L, N, C, NA e SONDA são as funções. A numeração dos bornes muda por fabricante: seguir o manual.</li>
<li><b>Sonda:</b> passar o cabo afastado dos cabos de força. Fixar no ar interno, longe da porta e do evaporador.</li>
<li><b>Aterramento:</b> ligar ao PE a placa, a porta do quadro, a carcaça e o compressor. Nunca usar o neutro como terra.</li>
<li><b>Cores:</b> PE verde-amarelo, neutro azul-claro. Fases em outras cores.</li>
<li><b>Gás R600a é inflamável:</b> instalar o painel fora do frigobar, afastado do compressor. Não furar o gabinete sem saber onde passa a tubulação.</li>
<li><b>Surtos:</b> prever DPS no quadro de distribuição que alimenta este painel.</li></ol>
<h2>Testes antes de entregar</h2><ol>
<li>Desenergizado: reapertar, testar continuidade do PE e ausência de curto entre os fios 5 e 6.</li>
<li>Medir a isolação com o controlador e os sinaleiros desconectados.</li>
<li>Energizar só o comando, com os cabos de X2:1 e X2:2 desligados. Conferir H1, S1, A1, K1 e H2.</li>
<li>Apertar o botão de teste do DR: tem de desligar tudo.</li>
<li>Ligar o compressor e comparar a corrente medida com a da placa.</li>
<li>Desligar e religar: o compressor deve esperar 5 min.</li></ol>
<p class="av"><b>Projeto preliminar.</b> A montagem e a energização exigem a conferência de profissional habilitado (NR-10 e ABNT NBR 5410).</p>"""
    return pagina(f, 4, "MATERIAIS E NOTAS", bloco(13, 10, 132, lista) + bloco(152, 10, 132, notas))


CSS = """@page{size:297mm 210mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Liberation Sans',Arial,sans-serif;color:#111}
section{position:relative;width:297mm;height:210mm;overflow:hidden;break-after:page}section:last-child{break-after:auto}
svg{position:absolute;inset:0;width:297mm;height:210mm;font-family:'Liberation Sans',Arial,sans-serif}
.b{position:absolute;font-size:3.1mm;line-height:1.35}h2{font-size:3.9mm;margin:2.6mm 0 1.2mm}p{margin:1.6mm 0}
table{border-collapse:collapse;width:100%}td,th{padding:.75mm 1.4mm;border-bottom:.2mm solid #bbb;vertical-align:top;text-align:left}
.g td,.g th{border:.2mm solid #999}th{background:#e9edf3}td:first-child{font-weight:700;white-space:nowrap}
ol{margin:0;padding-left:5mm}li{margin-bottom:.9mm}i{font-style:normal;font-weight:700;display:inline-block;width:9mm}
.n{color:#b3261e}.g i,i.g{color:#1a8a3a}.z{color:#1565c0}.av{border:.4mm solid #b3261e;padding:1.6mm 2mm}"""

if __name__ == "__main__":
    html = f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Painel de comando – Frigobar</title><style>{CSS}</style>{forca()}{comando()}{montagem()}{materiais()}</html>'
    with tempfile.TemporaryDirectory() as d:
        h = pathlib.Path(d) / "d.html"; h.write_text(html, encoding="utf-8")
        subprocess.run([CHROMIUM, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={PDF}", h.as_uri()], check=True, stderr=subprocess.DEVNULL)
    print(PDF)
