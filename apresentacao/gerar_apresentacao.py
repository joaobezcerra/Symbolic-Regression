# Gera a apresentação (PPTX) no tema Fake Beamer, com as fórmulas deduzidas pelo SymPy.
# Uso: python apresentacao/gerar_apresentacao.py  (precisa de python-pptx, sympy e matplotlib)
# Depois, para o PDF: soffice --headless --convert-to pdf apresentacao/Desafio_EV_PG.pptx
import io
import re
import sys
import tempfile
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc
from matplotlib.transforms import Affine2D
import sympy as sp
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent))
import desafio_pg as D  # noqa: E402
from gp import simbolica as gp_simbolica  # noqa: E402
import pandas as pd  # noqa: E402

AZUL = RGBColor(0x26, 0x26, 0x8C)
DATA = '11 de dezembro de 2026'
RODAPE = 'LSNIA | Desafio EV: programação genética'


# Matemática simbólica: deduções feitas pelo SymPy

# Ridge: gradiente do custo em forma matricial
def deducao_ridge():
    n, p = sp.symbols('n p', integer=True, positive=True)
    Z = sp.MatrixSymbol('Z', n, p)
    y = sp.MatrixSymbol('y', n, 1)
    beta = sp.MatrixSymbol(r'\beta', p, 1)
    lam = sp.Symbol(r'\lambda', positive=True)
    custo = (y - Z * beta).T * (y - Z * beta) + lam * beta.T * beta
    return sp.latex(custo.diff(beta))


# Ridge: encolhimento de uma componente da SVD (c = u^T y, s = valor singular)
def deducao_encolhimento():
    c, s, w = sp.symbols('c s w', real=True)
    lam = sp.Symbol(r'\lambda', positive=True)
    custo = (c - s * w)**2 + lam * w**2
    w_ridge = sp.solve(sp.diff(custo, w), w)[0]
    w_mqo = sp.solve(sp.diff(custo.subs(lam, 0), w), w)[0]
    fator = sp.simplify(w_ridge / w_mqo)
    return sp.latex(custo), sp.latex(w_ridge), sp.latex(w_mqo), sp.latex(fator)


# PG: escala linear, a e b que minimizam o erro de um programa f
def deducao_escala():
    a, b, n = sp.symbols('a b n', real=True)
    fm, ym, ffm, fym = sp.symbols(r'\langle{f}\rangle \langle{y}\rangle \langle{f^2}\rangle \langle{fy}\rangle', real=True)
    # Equações normais de sum (y - a - b f)^2, escritas com médias
    eq_a = sp.Eq(n * ym - n * a - b * n * fm, 0)
    eq_b = sp.Eq(n * fym - a * n * fm - b * n * ffm, 0)
    sol = sp.solve([eq_a, eq_b], [a, b], dict=True)[0]
    num, den = sp.fraction(sp.simplify(sol[b]))
    if den.could_extract_minus_sign():
        num, den = -num, -den
    return r'\frac{' + sp.latex(num) + '}{' + sp.latex(den) + '}', r'a = \langle{y}\rangle - b\,\langle{f}\rangle'


# Símbolos das entradas (padronizadas) usados nas equações
SIMB_A = {'ultimo_mp25': 'y_t', 'media_3d': r'\bar{y}_3', 'idade_leitura': 'a_t', 'ur': r'UR',
          'sen_ano': r'\sin\phi', 'cos_ano': r'\cos\phi', 'media_7d': r'\bar{y}_7', 'delta_1d': r'\Delta y_t'}
SIMB_B = {'linear': r'\hat{c}^{lin}', 'perfil': r'\bar{c}_h', 'sen_h': r'\sin\theta', 'cos_h': r'\cos\theta',
          'h_desde': 'h^-', 'h_ate': 'h^+', 'o3': r'[O_3]', 'no': '[NO]', 'no2': r'[NO_2]',
          'mp25': r'[MP_{2,5}]', 'mp10': r'[MP_{10}]', 'co': '[CO]'}


# Vírgula decimal nos números das equações
def br(latex):
    return re.sub(r'(\d)\.(\d)', r'\1{,}\2', latex)


# Equações finais: Ridge e PG do Desafio A
def equacoes_simbolicas_a():
    c = D.carregar_a()
    y = c['mp25']
    corte = int(0.8 * len(c))
    X = D.montar_entradas(c)
    ok = y.iloc[:corte].notna()
    x, alvo = X.iloc[:corte][ok], y.iloc[:corte][ok].to_numpy()
    ridge = D.Ridge().fit(x[D.SEM_VENTO].to_numpy(), alvo)
    pg = D.ConjuntoPG(n=5, nomes=D.MEMORIA, **D.PG_A).fit(x[D.MEMORIA].to_numpy(), alvo)
    simb = [sp.Symbol(SIMB_A[n]) for n in D.MEMORIA]
    eq_ridge = sp.Float(ridge.b0, 4) + sum(sp.Float(w, 3) * sp.Symbol(SIMB_A[n])
                                           for w, n in zip(ridge.w, D.SEM_VENTO))
    eqs_pg = [m.expressao_simbolica(simb) for m in pg.modelos]
    return br(sp.latex(eq_ridge)), [br(sp.latex(e)) for e in eqs_pg]


# Equações finais: correção da PG no Desafio B (1ª semente)
def equacoes_simbolicas_b(poluentes=('o3', 'mp25')):
    d = D.carregar_b()
    modelos, _ = D.treinar(d)
    saida = {}
    for col in poluentes:
        nomes = modelos[col]['PG'].modelos[0].nomes
        simb = [sp.Symbol(SIMB_B[n]) for n in nomes]
        saida[col] = br(sp.latex(modelos[col]['PG'].modelos[0].expressao_simbolica(simb)))
    return saida


# Número com vírgula decimal para as fórmulas
def num(v, d=2):
    return f'{v:.{d}f}'.replace('.', '{,}')


# Número com vírgula decimal para o texto
def txt(v, d=2):
    return f'{v:.{d}f}'.replace('.', ',')


# Regressão linear múltipla (MQO) do Desafio A no treino, como na aula de regressão múltipla [5]
def regressao_multipla_a():
    c = D.carregar_a()
    corte = int(0.8 * len(c))
    X = D.montar_entradas(c)[D.SEM_VENTO].iloc[:corte]
    y = c['mp25'].iloc[:corte]
    ok = y.notna() & X.notna().all(axis=1)
    X, y = X[ok], y[ok].to_numpy()
    n, k = X.shape
    r = {'n': n, 'linhas': X.assign(y=y).iloc[[0, 1, -1]], 'datas': X.index[[0, 1, -1]]}
    # Seis explicativas padronizadas: coeficientes, erros padrão, R² e F
    Z = ((X - X.mean()) / X.std(ddof=0)).to_numpy()
    A = np.c_[np.ones(n), Z]
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    e = y - A @ b
    s2 = e @ e / (n - k - 1)
    r['b'], r['ep'] = b, np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
    r['R2'] = 1 - e @ e / ((y - y.mean())**2).sum()
    r['F'] = (r['R2'] / k) / ((1 - r['R2']) / (n - k - 1))
    # Multicolinearidade: correlação entre y_t e a média de 3 dias, e VIF
    r['corr'] = X['ultimo_mp25'].corr(X['media_3d'])
    vif = []
    for j in range(k):
        Aj = np.c_[np.ones(n), np.delete(Z, j, axis=1)]
        res = Z[:, j] - Aj @ np.linalg.lstsq(Aj, Z[:, j], rcond=None)[0]
        vif.append(1 / (res @ res / n))
    r['vif'] = dict(zip(D.SEM_VENTO, vif))
    # Resíduos: autocorrelação, curtose e desvio por quartil de y_t
    es = pd.Series(e, index=X.index)
    r['autocorr'], r['curtose'] = es.autocorr(1), es.kurt()
    r['dp_quartil'] = es.groupby(pd.qcut(X['ultimo_mp25'], 4), observed=True).std().to_numpy()
    # Duas explicativas (y_t e UR) pelas fórmulas de Cov e Var, e a simples só com y_t
    x1, x2 = X['ultimo_mp25'].to_numpy(), X['ur'].to_numpy()
    C = np.cov(np.c_[x1, x2, y].T)
    den = C[0, 0] * C[1, 1] - C[0, 1]**2
    b1 = (C[0, 2] * C[1, 1] - C[1, 2] * C[0, 1]) / den
    b2 = (C[1, 2] * C[0, 0] - C[0, 2] * C[0, 1]) / den
    a = y.mean() - b1 * x1.mean() - b2 * x2.mean()
    A2 = np.c_[np.ones(n), x1, x2]
    e2 = y - A2 @ np.array([a, b1, b2])
    r['dupla'] = (a, b1, b2)
    r['ep_dupla'] = np.sqrt(np.diag(e2 @ e2 / (n - 3) * np.linalg.inv(A2.T @ A2)))
    r['R2_dupla'] = 1 - e2 @ e2 / ((y - y.mean())**2).sum()
    r['simples'] = np.polyfit(x1, y, 1)[::-1]
    r['r_yur'] = np.corrcoef(x1, x2)[0, 1]
    return r


# PG como transformação de variável: z = f(x) e depois y = a + b z (semente 4 do Desafio A)
def transformacao_pg():
    c = D.carregar_a()
    y = c['mp25']
    corte = int(0.8 * len(c))
    X = D.montar_entradas(c)
    ok = y.iloc[:corte].notna()
    pg = D.ConjuntoPG(n=5, nomes=D.MEMORIA, **D.PG_A).fit(X.iloc[:corte][ok][D.MEMORIA].to_numpy(),
                                                          y.iloc[:corte][ok].to_numpy())
    m = pg.modelos[4]
    f = gp_simbolica(m.programa, [sp.Symbol(SIMB_A[n]) for n in D.MEMORIA])
    return br(sp.latex(f)), m.a, m.b


# Montagem dos slides

# O .potx é um .pptx com outro tipo de conteúdo; troca o tipo para o python-pptx abrir
def abrir_modelo():
    potx = PASTA / 'modelo' / 'fake-beamer.potx'
    tmp = Path(tempfile.mkdtemp()) / 'tema.pptx'
    with zipfile.ZipFile(potx) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            dados = zin.read(item.filename)
            if item.filename == '[Content_Types].xml':
                dados = dados.replace(b'presentationml.template.main+xml', b'presentationml.presentation.main+xml')
            zout.writestr(item, dados)
    p = Presentation(tmp)
    # Remove o slide vazio do modelo
    sid = p.slides._sldIdLst[0]
    p.part.drop_rel(sid.rId)
    p.slides._sldIdLst.remove(sid)
    return p


# Fórmula LaTeX (mathtext) como imagem PNG
def imagem_formula(latex, tam):
    fig = plt.figure()
    fig.text(0, 0, f'${latex}$', fontsize=tam, color='#111111')
    buf = io.BytesIO()
    fig.savefig(buf, dpi=250, bbox_inches='tight', pad_inches=0.03, transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf


# Equação com vetores e matrizes: texto LaTeX, lista de linhas (entre parênteses) ou tupla de linhas (sem parênteses)
def imagem_matricial(partes, tam):
    dpi = 250
    fig = plt.figure(figsize=(40, 12), dpi=dpi)
    # Coordenadas em pixels, presas à figura (o corte do savefig não desalinha)
    t_id = Affine2D().scale(1 / (40 * dpi), 1 / (12 * dpi)) + fig.transFigure
    r = fig.canvas.get_renderer()
    em = tam * dpi / 72
    x, yc = 20.0, 1500.0
    for parte in partes:
        if isinstance(parte, str):
            t = fig.text(x, yc, f'${parte}$', fontsize=tam, va='center', transform=t_id, color='#111111')
            x += t.get_window_extent(r).width + 0.15 * em
            continue
        parens = isinstance(parte, list)
        cel = [[fig.text(0, 0, f'${c}$' if c else ' ', fontsize=tam, ha='center', va='center', transform=t_id, color='#111111')
                for c in linha] for linha in parte]
        larg = [max(cel[i][j].get_window_extent(r).width for i in range(len(cel))) for j in range(len(cel[0]))]
        alt = max(t.get_window_extent(r).height for linha in cel for t in linha) * 1.3
        H, gap, esp = alt * len(cel), (0.7 if parens else 0.25) * em, 0.22 * em
        x0 = x + (esp + 0.15 * em if parens else 0)
        for i, linha in enumerate(cel):
            cx = x0
            for j, t in enumerate(linha):
                t.set_position((cx + larg[j] / 2, yc + H / 2 - alt * (i + 0.5)))
                cx += larg[j] + gap
        x1 = x0 + sum(larg) + gap * (len(larg) - 1)
        if parens:
            lw = tam * 0.06
            fig.add_artist(Arc((x + esp, yc), 2 * esp, H * 1.04, theta1=90, theta2=270, transform=t_id, lw=lw, color='#111111'))
            x1 += 0.15 * em
            fig.add_artist(Arc((x1, yc), 2 * esp, H * 1.04, theta1=270, theta2=90, transform=t_id, lw=lw, color='#111111'))
            x1 += esp
        x = x1 + 0.35 * em
    buf = io.BytesIO()
    fig.savefig(buf, dpi=dpi, bbox_inches='tight', pad_inches=0.03, transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf


class Deck:
    def __init__(self):
        self.p = presentation = abrir_modelo()
        self.L = {l.name: l for l in presentation.slide_layouts}
        self.n = 0

    def ph(self, s, idx):
        return [x for x in s.placeholders if x.placeholder_format.idx == idx][0]

    # Data, rodapé e número da página
    def rodape(self, s):
        self.n += 1
        for ph in s.slide_layout.placeholders:
            if ph.placeholder_format.idx in (10, 11, 12):
                s.shapes.clone_placeholder(ph)
        textos = {10: DATA, 11: RODAPE, 12: str(self.n)}
        for ph in s.placeholders:
            idx = ph.placeholder_format.idx
            if idx in textos:
                ph.text_frame.text = textos[idx]

    # Lista com subitens (linhas que começam com >)
    def itens(self, tf, linhas, tam):
        tf.clear()
        for k, linha in enumerate(linhas):
            nivel = 1 if linha.startswith('>') else 0
            par = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            par.text = linha.lstrip('> ')
            par.level = nivel
            for r in par.runs:
                r.font.size = Pt(tam - 3 * nivel)

    def capa(self, titulo, autores, instituicao):
        s = self.p.slides.add_slide(self.L['Title Slide'])
        s.shapes.title.text = titulo
        self.ph(s, 13).text_frame.text = autores
        self.ph(s, 14).text_frame.text = instituicao
        self.ph(s, 15).text_frame.text = DATA

    def topicos(self, titulo, linhas, tam=20):
        s = self.p.slides.add_slide(self.L['Title and Content'])
        s.shapes.title.text = titulo
        self.itens(self.ph(s, 1).text_frame, linhas, tam)
        self.rodape(s)

    def comparacao(self, titulo, esq, dir_, tam=18):
        s = self.p.slides.add_slide(self.L['Comparison'])
        s.shapes.title.text = titulo
        self.ph(s, 1).text_frame.text = esq[0]
        self.itens(self.ph(s, 2).text_frame, esq[1:], tam)
        self.ph(s, 3).text_frame.text = dir_[0]
        self.itens(self.ph(s, 4).text_frame, dir_[1:], tam)
        self.rodape(s)

    # Slide de texto e fórmulas empilhados: t texto, m fórmula, v fórmula com vetores e matrizes
    def matematica(self, titulo, blocos, tam_texto=20, tam_formula=26):
        s = self.p.slides.add_slide(self.L['Title Only'])
        s.shapes.title.text = titulo
        largura = self.p.slide_width - Inches(1.2)
        topo, limite = Inches(1.25), Inches(6.75)
        pecas = []
        for tipo, conteudo in blocos:
            if tipo == 't':
                linhas = 1 + len(conteudo) // 85
                pecas.append(('t', conteudo, Pt(tam_texto * 1.45 * linhas + 6)))
            else:
                img = imagem_formula(conteudo, tam_formula) if tipo == 'm' else imagem_matricial(conteudo, tam_formula)
                from PIL import Image
                w_px, h_px = Image.open(img).size
                img.seek(0)
                w, h = Emu(int(w_px / 250 * 914400)), Emu(int(h_px / 250 * 914400))
                if w > largura - Inches(0.5):
                    h, w = Emu(int(h * (largura - Inches(0.5)) / w)), largura - Inches(0.5)
                pecas.append(('m', img, (w, h)))
        total = sum(pc[2] if pc[0] == 't' else pc[2][1] + Inches(0.12) for pc in pecas)
        escala = min(1.0, (limite - topo) / total)
        y = topo
        for tipo, conteudo, medida in pecas:
            if tipo == 't':
                tb = s.shapes.add_textbox(Inches(0.6), y, largura, medida)
                tb.text_frame.word_wrap = True
                tb.text_frame.text = conteudo
                for par in tb.text_frame.paragraphs:
                    for r in par.runs:
                        r.font.size = Pt(tam_texto * max(escala, 0.8))
                y += int(medida * max(escala, 0.8))
            else:
                w, h = int(medida[0] * escala), int(medida[1] * escala)
                s.shapes.add_picture(conteudo, Inches(1.0), y, w, h)
                y += h + int(Inches(0.12) * escala)
        self.rodape(s)

    def tabela(self, titulo, cab, linhas, destaque=(), nota=None, larg=None):
        s = self.p.slides.add_slide(self.L['Title Only'])
        s.shapes.title.text = titulo
        x, y, w = Emu(600000), Emu(1500000), self.p.slide_width - Emu(1200000)
        h = Emu(380000) * (len(linhas) + 1)
        t = s.shapes.add_table(len(linhas) + 1, len(cab), x, y, w, h).table
        if larg:
            for j, l in enumerate(larg):
                t.columns[j].width = int(w * l / sum(larg))
        for i, row in enumerate([cab] + linhas):
            for j, v in enumerate(row):
                cel = t.cell(i, j)
                cel.text = str(v)
                par = cel.text_frame.paragraphs[0]
                par.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                for r in par.runs:
                    r.font.size = Pt(15)
                    r.font.bold = i == 0 or i - 1 in destaque
                    if i == 0:
                        r.font.color.rgb = RGBColor(255, 255, 255)
                cel.fill.solid()
                if i == 0:
                    cel.fill.fore_color.rgb = AZUL
                elif i - 1 in destaque:
                    cel.fill.fore_color.rgb = RGBColor(0xE8, 0xE8, 0xF4)
                else:
                    cel.fill.fore_color.rgb = RGBColor(255, 255, 255)
        if nota:
            tb = s.shapes.add_textbox(x, y + h + Emu(250000), w, Emu(700000))
            tb.text_frame.word_wrap = True
            self.itens(tb.text_frame, nota, 15)
        self.rodape(s)

    def referencias(self, titulo, refs, tam=12):
        s = self.p.slides.add_slide(self.L['Title Only'])
        s.shapes.title.text = titulo
        tb = s.shapes.add_textbox(Inches(0.6), Inches(1.2), self.p.slide_width - Inches(1.2), Inches(5.4))
        tb.text_frame.word_wrap = True
        self.itens(tb.text_frame, [f'[{k + 1}] {r}' for k, r in enumerate(refs)], tam)
        self.rodape(s)


    # Coloca os slides na ordem dada pelos títulos e refaz a numeração
    def reordenar(self, titulos):
        lista = self.p.slides._sldIdLst
        por_titulo = {sl.shapes.title.text: sid for sl, sid in zip(self.p.slides, list(lista))}
        assert set(titulos) == set(por_titulo), set(por_titulo) ^ set(titulos)
        for sid in list(lista):
            lista.remove(sid)
        for t in titulos:
            lista.append(por_titulo[t])
        for k, sl in enumerate(self.p.slides, 1):
            for ph in sl.placeholders:
                if ph.placeholder_format.idx == 12:
                    ph.text_frame.text = str(k)


def main():
    print('Deduções simbólicas e equações (cerca de 30 s)...')
    grad = deducao_ridge()
    custo_c, w_ridge, w_mqo, fator = deducao_encolhimento()
    b_escala, a_escala = deducao_escala()
    eq_ridge_a, eqs_pg_a = equacoes_simbolicas_a()
    eqs_b = equacoes_simbolicas_b()
    rm = regressao_multipla_a()
    f_pg, a_pg, b_pg = transformacao_pg()

    d = Deck()
    d.capa('Previsão e reconstrução de poluentes com programação genética',
           'João Gabriel de Morais Bezerra\nBreno Ortiz Nalin',
           'LSNIA, Laboratório de Simulações Numéricas e Inteligência Artificial\nDesafio EV: Desafios A e B')

    d.comparacao('Os dois desafios',
                 ['Desafio A: MP2,5 de amanhã', '>Série diária, 2018 a 2022 (1375 dias)',
                  '>Prever o dia seguinte só com o passado', '>MP2,5 faltante em 5,7% dos dias',
                  '>Vento faltante em blocos de até 55 dias'],
                 ['Desafio B: lacunas horárias', '>Seis poluentes, jun a ago de 2024 (1752 h)',
                  '>Preencher as horas sem medição', '>Cerca de 3% faltante, lacunas de até 6 h',
                  '>NO com 271 zeros (MAPE instável)'])

    # Formulação do problema
    d.matematica('Formulação do Desafio A', [
        ('t', 'O MP2,5 de amanhã é uma função do que já foi medido até hoje, mais um ruído:'),
        ('m', r'y_{t+1} = f(\mathbf{x}_t) + \varepsilon_{t+1}'),
        ('t', 'As entradas usam só o passado (tudo deslocado um dia):'),
        ('m', r'\mathbf{x}_t = (y_t,\ \bar{y}_3,\ \bar{y}_7,\ \Delta y_t,\ a_t,\ UR_t,\ \sin\phi_t,\ \cos\phi_t,\ \ldots)'),
        ('m', r'\phi_t = \frac{2\pi\,(d_t - 1)}{365{,}25}\qquad \Delta y_t = y_t - y_{t-1}'),
        ('t', 'O objetivo é a função que erra menos fora da amostra:'),
        ('m', r'\hat{f} = \mathrm{arg\,min}_{f \in \mathcal{F}}\ \sum_{t} \left(y_{t+1} - f(\mathbf{x}_t)\right)^2'),
    ])
    d.matematica('Formulação do Desafio B', [
        ('t', 'Numa lacuna entre as medições a e b, a interpolação linear é o ponto de partida:'),
        ('m', r'\hat{c}^{lin}_t = c_a + \frac{t - a}{b - a}\,(c_b - c_a),\qquad a < t < b'),
        ('t', 'O valor real é a interpolação mais uma correção que depende do contexto:'),
        ('m', r'c_t = \hat{c}^{lin}_t + g(\mathbf{x}_t) + \varepsilon_t'),
        ('m', r'\mathbf{x}_t = (\hat{c}^{lin}_t,\ \bar{c}_{h(t)},\ \sin\theta_t,\ \cos\theta_t,\ h^-_t,\ h^+_t,\ \mathrm{outros\ poluentes})'),
        ('t', 'Como o valor real nas lacunas é desconhecido, g é aprendida em lacunas artificiais M:'),
        ('m', r'\hat{g} = \mathrm{arg\,min}_{g}\ \sum_{t \in M} \left(c_t - \hat{c}^{lin}_t - g(\mathbf{x}_t)\right)^2'),
    ])
    d.matematica('Métricas de avaliação', [
        ('t', 'Todas calculadas só no período de teste (A) ou nas horas escondidas (B):'),
        ('m', r'R^2 = 1 - \frac{\sum_i (y_i - \hat{y}_i)^2}{\sum_i (y_i - \bar{y})^2}'),
        ('m', r'\mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_i (y_i - \hat{y}_i)^2}'),
        ('m', r'\mathrm{MAPE} = \frac{100\%}{n}\sum_{i:\,y_i > 0} \left|\frac{y_i - \hat{y}_i}{y_i}\right|'),
        ('t', 'O MAPE ignora valores nulos e explode perto de zero (caso do NO).'),
    ], tam_formula=24)

    d.topicos('Como resolvemos', [
        'Carregar os dados e conferir o calendário (sem buracos)',
        'Explorar séries e faltantes: quantos, onde e maior lacuna',
        'Dividir no tempo: treino, validação e teste, sem embaralhar',
        'Ajustar os modelos só no treino',
        'Escolher na validação, com regra definida antes do teste',
        'Avaliar no teste com R², RMSE e MAPE',
        'Um único script: python desafio_pg.py (cerca de 2 min)'])

    # Regressão linear múltipla no nosso problema (no estilo da aula de MAE0229 [5])
    d.matematica('Dados como vetores: Desafio A', [
        ('t', 'Cada dia t é uma observação do alvo (MP2,5 de amanhã) e de k = 6 explicativas:'),
        ('v', [[[r'y_{t+1}'], [r'y_t'], [r'\bar{y}_{3,t}'], [r'a_t'], [r'UR_t'], [r'\sin\phi_t'], [r'\cos\phi_t']],
              '=',
              [[r'y_2'], [r'y_1'], [r'\bar{y}_{3,1}'], [r'a_1'], [r'UR_1'], [r'\sin\phi_1'], [r'\cos\phi_1']], ',',
              [[r'y_3'], [r'y_2'], [r'\bar{y}_{3,2}'], [r'a_2'], [r'UR_2'], [r'\sin\phi_2'], [r'\cos\phi_2']],
              r',\ \ldots,',
              [[r'y_{n+1}'], [r'y_n'], [r'\bar{y}_{3,n}'], [r'a_n'], [r'UR_n'], [r'\sin\phi_n'], [r'\cos\phi_n']]]),
        ('t', 'yₜ: MP2,5 de hoje; ȳ₃: média de 3 dias; aₜ: dias desde a última leitura; URₜ: umidade; φₜ: fase do ano.'),
    ], tam_formula=22)

    d.matematica('Dados como vetores: Desafio B', [
        ('t', 'Cada hora t de uma lacuna artificial é uma observação da correção e do seu contexto:'),
        ('v', [[[r'r_t'], [r'\hat{c}^{lin}_t'], [r'\bar{c}_{h(t)}'], [r'h^-_t'], [r'h^+_t'], [r'[P]_t']],
              '=',
              [[r'c_t - \hat{c}^{lin}_t'], [r'\mathrm{interpolação}'], [r'\mathrm{perfil\ horário}'],
               [r'\mathrm{horas\ desde\ a\ medição}'], [r'\mathrm{horas\ até\ a\ medição}'], [r'\mathrm{outros\ poluentes}']],
              r',\qquad t \in M']),
        ('t', 'O alvo é o quanto o valor real se afasta da interpolação linear naquela hora.'),
    ], tam_formula=22)

    d.matematica('Modelo de regressão múltipla (Desafio A)', [
        ('t', 'Modelo com k = 6 explicativas, como na aula de regressão múltipla [5]:'),
        ('m', r'y_{t+1} = \alpha + \beta_1 y_t + \beta_2 \bar{y}_{3,t} + \beta_3 a_t + \beta_4 UR_t'
              r' + \beta_5 \sin\phi_t + \beta_6 \cos\phi_t + \varepsilon_t,\qquad \varepsilon_t \approx N(0, \sigma^2),\quad t = 1, \ldots, n'),
        ('t', f'Em forma matricial, com os dados reais do treino (n = {rm["n"]} dias):'),
        ('v', [[[r'y_{2}'], [r'y_{3}'], [r'\vdots'], [r'y_{n+1}']], '=',
              [['1', r'y_1', r'\bar{y}_{3,1}', r'a_1', r'UR_1', r'\sin\phi_1', r'\cos\phi_1'],
               ['1', r'y_2', r'\bar{y}_{3,2}', r'a_2', r'UR_2', r'\sin\phi_2', r'\cos\phi_2'],
               [r'\vdots'] * 7,
               ['1', r'y_n', r'\bar{y}_{3,n}', r'a_n', r'UR_n', r'\sin\phi_n', r'\cos\phi_n']],
              [[r'\alpha'], [r'\beta_1'], [r'\vdots'], [r'\beta_6']], '+',
              [[r'\varepsilon_1'], [r'\varepsilon_2'], [r'\vdots'], [r'\varepsilon_n']]]),
        ('v', [[[num(v)] for v in rm['linhas']['y'].iloc[:2]] + [[r'\vdots'], [num(rm['linhas']['y'].iloc[2])]], '=',
              [['1'] + [num(v) for v in rm['linhas'].iloc[i][D.SEM_VENTO]] for i in range(2)]
              + [[r'\vdots'] * 7] + [['1'] + [num(v) for v in rm['linhas'].iloc[2][D.SEM_VENTO]]],
              [[r'\alpha'], [r'\beta_1'], [r'\vdots'], [r'\beta_6']], '+',
              [[r'\varepsilon_1'], [r'\varepsilon_2'], [r'\vdots'], [r'\varepsilon_n']],
              r'\qquad \mathbf{y} = Z\beta + \varepsilon']),
        ('t', f'Primeiras linhas: {rm["datas"][0]:%d/%m/%Y} e {rm["datas"][1]:%d/%m/%Y}; última: {rm["datas"][2]:%d/%m/%Y}.'),
    ], tam_formula=20)

    d.matematica('Mínimos quadrados: equações normais', [
        ('m', r'SS(a, b_1, \ldots, b_6) = \sum_{t=1}^{n} \left(y_{t+1} - (a + b_1 y_t + b_2 \bar{y}_{3,t} + \cdots + b_6 \cos\phi_t)\right)^2 \ \Rightarrow\ \min'),
        ('t', 'Derivando em cada coeficiente e igualando a zero:'),
        ('v', [[[r'\frac{\partial SS}{\partial a} = 0'], [r'\frac{\partial SS}{\partial b_1} = 0'], [r'\vdots'],
               [r'\frac{\partial SS}{\partial b_6} = 0']],
              r'\quad\Longrightarrow\quad',
              [[r'\sum_t \left(y_{t+1} - \hat{y}_{t+1}\right) = 0'], [r'\sum_t y_t \left(y_{t+1} - \hat{y}_{t+1}\right) = 0'],
               [r'\vdots'], [r'\sum_t \cos\phi_t \left(y_{t+1} - \hat{y}_{t+1}\right) = 0']]]),
        ('t', 'São 7 equações lineares em 7 incógnitas; na forma matricial:'),
        ('m', r'Z^T Z\, b = Z^T \mathbf{y} \quad\Longrightarrow\quad b = (Z^T Z)^{-1} Z^T \mathbf{y}'),
        ('t', 'É a Ridge com λ = 0. A Ridge só soma λI a ZᵀZ (slides seguintes).'),
    ], tam_formula=22)

    a2, b1, b2 = rm['dupla']
    ep2 = rm['ep_dupla']
    d.matematica('Duas explicativas: MP2,5 e umidade', [
        ('t', 'Com duas explicativas (yₜ e URₜ), as fórmulas da aula dão a solução direto:'),
        ('m', r'b_1 = \frac{Cov(y_t, y)\,Var(UR) - Cov(UR, y)\,Cov(y_t, UR)}{Var(y_t)\,Var(UR) - [Cov(y_t, UR)]^2},\qquad a = \bar{y} - b_1 \bar{y}_t - b_2 \overline{UR}'),
        ('t', 'Nos dados de treino:'),
        ('v', [((r'\hat{y}_{t+1}', '=', num(a2), '+', num(b1, 3) + r'\,y_t', '-', num(-b2, 3) + r'\,UR_t'),
               (r'(e.p.)', '', f'({num(ep2[0])})', '', f'({num(ep2[1], 3)})', '', f'({num(ep2[2], 3)})')),
              r'\qquad R^2 = ' + num(rm['R2_dupla'], 2)]),
        ('t', f'Cada 1 µg/m³ a mais hoje, com a umidade fixa, soma {txt(b1)} µg/m³ amanhã; '
              f'cada ponto de umidade, com o MP2,5 fixo, tira {txt(-b2)} µg/m³.'),
        ('t', 'Sem a umidade, a regressão simples superestima o efeito do MP2,5 de hoje:'),
        ('m', r'\hat{y}_{t+1} = ' + num(rm['simples'][0]) + ' + ' + num(rm['simples'][1], 3) + r'\,y_t\qquad ('
              + num(rm['simples'][1], 3) + r' > ' + num(b1, 3) + r')'),
        ('t', 'Parte do efeito aparente de yₜ imita a umidade: dias secos acumulam poluição (correlação '
              + txt(rm['r_yur']) + ').'),
    ], tam_formula=20)

    lin = [r'\hat{y}_{t+1}', '=', num(rm['b'][0])]
    ep = ['(e.p.)', '', f'({num(rm["ep"][0])})']
    for v, e_, nome in zip(rm['b'][1:], rm['ep'][1:], D.SEM_VENTO):
        lin += ['-' if v < 0 else '+', num(abs(v)) + r'\,z(' + SIMB_A[nome] + ')']
        ep += ['', f'({num(e_)})']
    tval = rm['b'] / rm['ep']
    d.matematica('Coeficientes estimados com 6 explicativas', [
        ('t', 'Entradas padronizadas (z), para comparar o peso de cada uma; erro padrão entre parênteses:'),
        ('v', [(tuple(lin), tuple(ep))]),
        ('m', r'R^2 = ' + num(rm['R2'], 3) + r',\qquad F = \frac{R^2 / k}{(1 - R^2)/(n - k - 1)} = ' + num(rm['F'], 1)
              + r' \approx F_{6,\,' + str(rm['n'] - 7) + r'}'),
        ('t', 'Teste t de cada coeficiente (H₀: βⱼ = 0):'),
        ('m', r't_j = \frac{b_j}{e.p.(b_j)}:\qquad t_{y_t} = ' + num(tval[1], 1) + r',\quad t_{UR} = ' + num(tval[4], 1)
              + r',\quad t_{\cos\phi} = ' + num(tval[6], 1) + r',\quad t_{a_t} = ' + num(tval[3], 1)),
        ('t', 'O MP2,5 de hoje pesa mais; a idade da leitura (aₜ) não é significativa. '
              'A Ridge final tem quase os mesmos coeficientes (λ pequeno).'),
    ], tam_formula=20)

    vif = rm['vif']
    d.matematica('Multicolinearidade e precisão', [
        ('t', 'Variância de um coeficiente com duas explicativas correlacionadas [5]:'),
        ('m', r'Var(b_1) = \frac{\sigma^2}{n\,Var(x_1)} \cdot \frac{1}{1 - r^2_{x_1 x_2}}'),
        ('t', 'No nosso problema, o MP2,5 de hoje e a média de 3 dias andam juntos:'),
        ('m', r'r_{y_t,\,\bar{y}_3} = ' + num(rm['corr'], 3) + r'\quad\Longrightarrow\quad \frac{1}{1 - r^2} = '
              + num(1 / (1 - rm['corr']**2), 2)),
        ('t', 'Com todas as explicativas, o fator de inflação da variância (VIF):'),
        ('m', r'VIF_j = \frac{1}{1 - R_j^2}:\qquad VIF_{y_t} = ' + num(vif['ultimo_mp25'])
              + r',\quad VIF_{\bar{y}_3} = ' + num(vif['media_3d']) + r',\quad VIF_{UR} = ' + num(vif['ur'])
              + r',\quad VIF_{a_t} = ' + num(vif['idade_leitura'])),
        ('t', 'Por isso b₂ (média de 3 dias) sai negativo mesmo tendo correlação positiva com o alvo: os dois coeficientes '
              'dividem a mesma informação. A Ridge troca um pouco de viés por menos variância somando λI.'),
    ], tam_formula=22)

    dq = rm['dp_quartil']
    d.matematica('Gauss-Markov no nosso problema', [
        ('m', r'y_{t+1} = \alpha + \beta_1 x_{1t} + \cdots + \beta_k x_{kt} + \varepsilon_t'),
        ('t', 'Conferidas nos resíduos da regressão múltipla no treino:'),
        ('m', r'1.\ E[\varepsilon_t] = 0:\ \mathrm{garantida\ pelo\ intercepto}'),
        ('m', r'2.\ D[\varepsilon_t] = \sigma^2:\ \mathrm{falha};\ \mathrm{desvio\ dos\ resíduos\ vai\ de\ }' + num(dq[0], 1)
              + r'\ \mathrm{a\ }' + num(dq[-1], 1) + r'\ \mathrm{do\ 1º\ ao\ 4º\ quartil\ de\ } y_t'),
        ('m', r'3.\ cov(\varepsilon_t, \varepsilon_{t-1}) = 0:\ \mathrm{ok},\ \mathrm{autocorrelação} = ' + num(rm['autocorr'], 3)),
        ('m', r'4.\ \varepsilon_t\ \mathrm{independe\ de\ } x_t:\ \mathrm{entradas\ só\ do\ passado}'),
        ('m', r'5.\ \varepsilon_t \approx N(0, \sigma^2):\ \mathrm{caudas\ pesadas},\ \mathrm{excesso\ de\ curtose} = ' + num(rm['curtose'], 2)),
        ('t', 'Os picos violam 2 e 5: os erros padrão da teoria ficam otimistas. Por isso escolhemos '
              'o modelo por validação em janelas no tempo, e não por testes t.'),
    ], tam_formula=20)

    d.matematica('Desafio B como regressão da correção', [
        ('t', 'A parte linear da correção é uma regressão múltipla sobre as horas escondidas M:'),
        ('m', r'c_t - \hat{c}^{lin}_t = \alpha + \beta_1 \hat{c}^{lin}_t + \beta_2 \bar{c}_{h(t)} + \beta_3 \sin\theta_t'
              r' + \beta_4 \cos\theta_t + \beta_5 h^-_t + \beta_6 h^+_t + \sum_P \gamma_P [P]_t + \varepsilon_t'),
        ('v', [[[r'r_{t_1}'], [r'\vdots'], [r'r_{t_m}']], '=',
              [['1', r'\hat{c}^{lin}_{t_1}', r'\bar{c}_{h(t_1)}', r'\sin\theta_{t_1}', r'\cos\theta_{t_1}', r'h^-_{t_1}', r'h^+_{t_1}', r'[P]_{t_1}'],
               [r'\vdots'] * 8,
               ['1', r'\hat{c}^{lin}_{t_m}', r'\bar{c}_{h(t_m)}', r'\sin\theta_{t_m}', r'\cos\theta_{t_m}', r'h^-_{t_m}', r'h^+_{t_m}', r'[P]_{t_m}']],
              [[r'\alpha'], [r'\vdots'], [r'\gamma_P']], '+',
              [[r'\varepsilon_{t_1}'], [r'\vdots'], [r'\varepsilon_{t_m}']]]),
        ('t', 'Os outros poluentes medidos na mesma hora são explicativas fortes (NO e NO₂ do mesmo sensor; MP2,5 e MP10 das mesmas fontes).'),
        ('t', 'Ridge resolve esta parte linear; a PG procura termos não lineares, como tanh([NO]) para o O₃.'),
    ], tam_formula=20)

    # Ridge
    d.matematica('Ridge: do custo à solução', [
        ('t', 'Custo: erro quadrático mais a penalidade L2 sobre os coeficientes [1, 2, 5, 6]:'),
        ('m', r'J(\beta) = \|y - Z\beta\|^2 + \lambda\,\|\beta\|^2'),
        ('t', 'Gradiente calculado pelo SymPy:'),
        ('m', r'\nabla_\beta J = ' + grad),
        ('t', 'Igualando a zero, chegamos à solução fechada (com λ = 0 volta a ser mínimos quadrados):'),
        ('m', r'(Z^T Z + \lambda I)\,\hat{\beta} = Z^T y \quad\Longrightarrow\quad \hat{\beta} = (Z^T Z + \lambda I)^{-1} Z^T y'),
    ])
    d.matematica('Ridge: encolhimento e escolha de λ', [
        ('t', 'Com Z = U S Vᵀ, cada direção singular vira um problema de uma variável (SymPy):'),
        ('m', r'\min_w\ ' + custo_c + r'\quad\Longrightarrow\quad w_{Ridge} = ' + w_ridge
         + r',\qquad w_{MQO} = ' + w_mqo),
        ('m', r'\frac{w_{Ridge}}{w_{MQO}} = ' + fator + r'\ \in (0, 1)'),
        ('t', 'O peso encolhe sem zerar, mais forte nas direções fracas (s pequeno, multicolinearidade).'),
        ('t', 'λ é escolhido por validação cruzada deixa um de fora, em forma fechada [3, 4, 11]:'),
        ('m', r'e_i^{LOO} = \frac{y_i - \hat{y}_i}{1 - h_{ii}},\qquad h_{ii} = \sum_j U_{ij}^2\,\frac{s_j^2}{s_j^2 + \lambda},\qquad \lambda \in \{0{,}01;\ 0{,}1;\ 1;\ 10;\ 100\}'),
    ])

    d.matematica('Não linear via regressão linear', [
        ('t', 'Na aula, uma transformação escolhida à mão torna o modelo linear nos parâmetros [5]:'),
        ('m', r'y = \alpha + \beta_1 f(x_1) + \beta_2 g(x_2) + \varepsilon\quad\overset{z_1 = f(x_1),\ z_2 = g(x_2)}{\longrightarrow}\quad y = \alpha + \beta_1 z_1 + \beta_2 z_2 + \varepsilon'),
        ('t', 'Na PG, a transformação z = f(x) não é escolhida: ela é evoluída. Depois, a e b saem por MQO:'),
        ('m', r'z_t = f(\mathbf{x}_t)\quad\Longrightarrow\quad y_{t+1} = a + b\,z_t + \varepsilon_t'),
        ('t', 'Exemplo real (Desafio A, semente 4), com entradas padronizadas:'),
        ('m', r'z_t = ' + f_pg),
        ('m', r'\hat{y}_{t+1} = ' + num(a_pg) + ' + ' + num(b_pg) + r'\,z_t'),
        ('t', 'O max cria dois regimes: quando o MP2,5 sobe (Δyₜ > 0) ou no inverno (cos φ < 0), a previsão sobe mais.'),
    ], tam_formula=22)

    # Programação genética
    d.matematica('Programação genética', [
        ('t', 'Cada indivíduo é uma equação em árvore, montada com funções e variáveis [7]:'),
        ('m', r'\mathcal{F} = \{\,+,\ -,\ \times,\ \div,\ \max,\ \min,\ \sqrt{|\cdot|},\ \log(1 + |\cdot|),\ \tanh\,\} \ \cup\ \{x_1, \ldots, x_p\} \ \cup\ \mathbb{R}'),
        ('t', 'A cada geração: seleção por torneio, cruzamento de subárvores, mutação e elitismo.'),
        ('t', 'Escala linear [8]: a PG procura só a forma f; a e b saem dos mínimos quadrados (SymPy):'),
        ('m', r'\min_{a,b}\ \sum_i (y_i - a - b\,f_i)^2 \quad\Longrightarrow\quad b = ' + b_escala
         + r' = \frac{\mathrm{Cov}(f, y)}{\mathrm{Var}(f)},\qquad ' + a_escala),
        ('t', 'Aptidão: erro normalizado mais penalidade por tamanho; previsão = mediana de K sementes:'),
        ('m', r'\Phi(f) = \frac{\sum_i (y_i - a - b f_i)^2}{\sum_i (y_i - \bar{y})^2} + c\,|f|,\qquad \hat{y} = \mathrm{med}_{k=1..K}\ (a_k + b_k f_k)'),
    ])
    d.matematica('Ridge + PG: por que combinar', [
        ('t', 'A Ridge resolve a parte linear de forma exata e estável; a PG busca a forma não linear [9, 10].'),
        ('t', 'Combinação usada (média simples das previsões):'),
        ('m', r'\hat{y}^{A}_{t+1} = \frac{1}{2}\left(\hat{y}^{Ridge}_{t+1} + \hat{y}^{PG}_{t+1}\right)'),
        ('m', r'\hat{c}^{B}_t = \hat{c}^{lin}_t + \frac{1}{2}\left(\hat{g}^{Ridge}(\mathbf{x}_t) + \hat{g}^{PG}(\mathbf{x}_t)\right)'),
        ('t', 'Os erros dos dois modelos são diferentes, então a média reduz a variância.'),
        ('t', 'Na literatura, o mesmo princípio aparece na PG multigene (MGGP), em que a regressão linear pesa os termos evoluídos [9].'),
    ])

    # Escolha do modelo
    d.matematica('Escolha do modelo: regra de 1 EP', [
        ('t', 'Os 80% iniciais viram K = 8 janelas cronológicas; o modelo m treina antes de cada janela k:'),
        ('m', r'\overline{\mathrm{RMSE}}_m = \frac{1}{K}\sum_{k=1}^{K}\mathrm{RMSE}_{m,k},\qquad \mathrm{EP}_m = \frac{s_m}{\sqrt{K}}'),
        ('t', 'Fica o modelo mais simples dentro de um erro padrão do melhor [11]:'),
        ('m', r'm^\ast = \mathrm{mais\ simples}\ \left\{\, m : \overline{\mathrm{RMSE}}_m \leq \overline{\mathrm{RMSE}}_{best} + \mathrm{EP}_{best} \,\right\}'),
        ('m', r'6{,}729 + 0{,}819 = 7{,}548 \quad\Longrightarrow\quad m^\ast = \mathrm{Ridge\ (sem\ vento)}'),
        ('t', 'No Desafio B, um método complexo só entra se reduzir o RMSE da validação em 2% ou mais.'),
    ])

    d.tabela('Desafio A: resultados',
             ['Modelo', 'RMSE val.', 'R² teste', 'RMSE teste', 'MAPE teste', 'RMSE picos'],
             [['Persistência', '7,98', '0,496', '8,73', '43,2%', '15,5'],
              ['Ridge (sem vento), escolhida', '7,13', '0,585', '7,93', '40,9%', '18,5'],
              ['PG (sem vento)', '7,12', '0,557', '8,19', '42,2%', '20,1'],
              ['PG (memória 7d)', '6,96', '0,569', '8,07', '41,2%', '19,8'],
              ['Média Ridge + PG', '6,99', '0,580', '7,97', '40,8%', '19,1'],
              ['PG (todas as entradas)', '6,73', '0,533', '8,40', '39,9%', '21,4']],
             destaque=(1,), larg=[3.2, 1, 1, 1, 1, 1],
             nota=['Diferenças de validação ficam dentro de 1 erro padrão (cerca de 0,9): vence o mais simples.',
                   'A PG com todas as entradas venceu a validação e caiu no teste: sobreajuste à meteorologia.'])

    d.comparacao('Desafio A: o que os resultados mostram',
                 ['O que funcionou', '>Todos os modelos batem a persistência', '>Ridge: R² 0,585 contra 0,496',
                  '>A PG redescobriu a mesma relação da Ridge', '>A regra de 1 EP evitou o sobreajuste'],
                 ['Limitação', '>Inverno seco de 2021 (21/07 a 02/09)', '>MP2,5 médio 29,5 contra 15,1 no resto',
                  '>15 dos 19 dias de pico do teste', '>Modelos subestimam picos em 15 a 18 µg/m³'])

    d.matematica('Desafio A: equações obtidas', [
        ('t', 'Equações simplificadas pelo SymPy. Ridge (entradas padronizadas):'),
        ('m', r'\hat{y}_{t+1} = ' + eq_ridge_a),
        ('t', 'PG, sementes 0 e 3: chegaram sozinhas à mesma equação, quase linear:'),
        ('m', r'\hat{y}_{t+1} = ' + eqs_pg_a[0]),
        ('t', 'PG, semente 4: descobriu dois regimes com um max:'),
        ('m', r'\hat{y}_{t+1} = ' + eqs_pg_a[4]),
        ('t', 'Mesmos sinais da Ridge: o passado e a tendência sobem, a umidade e o verão (cos φ) descem.'),
    ], tam_formula=20)

    d.topicos('Desafio B: lacunas artificiais', [
        'Escondemos blocos de 2 a 6 h de valores conhecidos (5% de cada série)',
        '>NO e NO₂ somem juntos (mesmo sensor); 20 sorteios por período',
        'Treino até a hora 1152, validação até 1392, teste até o fim',
        'Ridge e PG aprendem a correção g a partir de:',
        '>perfil horário, hora do dia e outros poluentes',
        '>horas desde a última (h⁻) e até a próxima (h⁺) medição',
        'Novo método: média das correções da Ridge e da PG'], 19)

    d.tabela('Desafio B: resultados no teste',
             ['Poluente', 'Escolhido', 'R²', 'RMSE', 'MAPE', 'RMSE linear'],
             [['O₃', 'Média Ridge + PG', '0,932', '11,0', '35,2%', '19,1'],
              ['NO', 'Ridge', '0,746', '10,7', '134,1%', '20,2'],
              ['NO₂', 'Ridge', '0,830', '9,8', '26,4%', '16,9'],
              ['MP2,5', 'Média Ridge + PG', '0,814', '8,4', '28,1%', '10,1'],
              ['MP10', 'Média Ridge + PG', '0,843', '32,1', '23,8%', '37,6'],
              ['CO', 'Ridge', '0,831', '159,0', '31,7%', '342,2']],
             destaque=(0, 3, 4), larg=[1.2, 2.4, 1, 1, 1, 1.3],
             nota=['Em todos os poluentes o erro cai bastante em relação à interpolação linear.',
                   '324 horas vazias preenchidas; uma coluna indica o método de cada valor.'])

    d.matematica('Desafio B: correções da PG', [
        ('t', 'Simplificadas pelo SymPy. O₃: a correção diminui com o NO, que consome O₃:'),
        ('m', r'\hat{g}_{O_3} = ' + eqs_b['o3']),
        ('t', 'MP2,5: a correção segue o MP10 e o CO, que vêm das mesmas fontes:'),
        ('m', r'\hat{g}_{MP_{2,5}} = ' + eqs_b['mp25']),
        ('t', 'Valor reconstruído: interpolação linear mais a correção.'),
        ('m', r'\hat{c}_t = \hat{c}^{lin}_t + \hat{g}(\mathbf{x}_t)'),
    ], tam_formula=20)

    d.topicos('Conclusões', [
        'O problema foi escrito como uma busca por f e g com erro mínimo',
        'A Ridge tem solução fechada; a PG busca a forma da equação',
        'No A, a Ridge vence e a PG redescobre a mesma relação',
        'No B, a média Ridge + PG é a melhor em O₃, MP2,5 e MP10',
        'Próximo passo: tratar os picos do inverno seco',
        'Código: github.com/joaobezcerra/Desafio-Ev',
        'Trabalho desenvolvido no LSNIA'], 20)

    d.referencias('Referências', [
        'IBM. O que é regressão ridge? 2023. ibm.com/br-pt/think/topics/ridge-regression',
        'Soczi, M. Ridge regression: step by step introduction with example. Medium. '
        'medium.com/@msoczi/ridge-regression-step-by-step-introduction-with-example-0d22dddb7d54',
        'DataCamp. Tutorial de regressão Lasso e Ridge em Python. 2024. datacamp.com/pt/tutorial/tutorial-lasso-ridge-regression',
        'Turing Talks #20: Regressão de Ridge e Lasso. Medium. '
        'medium.com/turing-talks/turing-talks-20-regress%C3%A3o-de-ridge-e-lasso-a0fc467b5629',
        'IME USP, MAE0229. Aula 4: Regressão linear múltipla. users.ime.usp.br/~yambar/MAE0229',
        'Hoerl, A. E.; Kennard, R. W. Ridge regression: biased estimation for nonorthogonal problems. '
        'Technometrics, 12(1), 1970.',
        'Koza, J. R. Genetic Programming: on the programming of computers by means of natural selection. MIT Press, 1992.',
        'Keijzer, M. Improving symbolic regression with interval arithmetic and linear scaling. EuroGP 2003, LNCS 2610.',
        'Searson, D. P.; Leahy, D. E.; Willis, M. J. GPTIPS: an open source genetic programming toolbox '
        'for multigene symbolic regression. IMECS 2010.',
        'La Cava, W. et al. Learning concise representations for regression by evolving networks of trees (FEAT). ICLR 2019.',
        'Hastie, T.; Tibshirani, R.; Friedman, J. The Elements of Statistical Learning. 2ª ed., Springer, 2009.',
    ], tam=14)

    # Apresentação principal de 10 minutos; o resto vira apêndice para as perguntas
    PRINCIPAL = [
        'Previsão e reconstrução de poluentes com programação genética',
        'Os dois desafios',
        'Formulação do Desafio A',
        'Formulação do Desafio B',
        'Modelo de regressão múltipla (Desafio A)',
        'Multicolinearidade e precisão',
        'Ridge: do custo à solução',
        'Programação genética',
        'Escolha do modelo: regra de 1 EP',
        'Desafio A: resultados',
        'Desafio A: equações obtidas',
        'Desafio B: resultados no teste',
        'Conclusões',
        'Referências',
    ]
    apendice = [sl.shapes.title.text for sl in d.p.slides if sl.shapes.title.text not in PRINCIPAL]
    # Número de cada slide do apêndice, para achar rápido nas perguntas
    inicio = len(PRINCIPAL) + 2
    apendice_num = [f'{t} ({inicio + k})' for k, t in enumerate(apendice)]
    meio = (len(apendice) + 1) // 2
    d.comparacao('Apêndice: slides de apoio', ['Para as perguntas'] + ['>' + t for t in apendice_num[:meio]],
                 [' '] + ['>' + t for t in apendice_num[meio:]], 14)
    d.reordenar(PRINCIPAL + ['Apêndice: slides de apoio'] + apendice)

    destino = PASTA / 'Desafio_EV_PG.pptx'
    d.p.save(destino)
    print('Salvo em', destino, 'com', d.n + 1, 'slides')


if __name__ == '__main__':
    main()
