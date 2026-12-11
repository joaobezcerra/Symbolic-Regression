# Gera a apresentação (PPTX, 15 slides) no tema Fake Beamer; as equações finais são simplificadas pelo SymPy.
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
import sympy as sp
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent))
import desafio_pg as D  # noqa: E402

AZUL = RGBColor(0x26, 0x26, 0x8C)
DATA = '11 de dezembro de 2026'
LAB = 'Laboratório de Simulações Numéricas e Inteligência Artificial'
RODAPE = LAB


# Símbolos das entradas (padronizadas) usados na equação da PG
SIMB_A = {'ultimo_mp25': 'y_t', 'media_3d': r'\bar{y}_3', 'idade_leitura': 'a_t', 'ur': r'UR',
          'sen_ano': r'\sin\phi', 'cos_ano': r'\cos\phi', 'media_7d': r'\bar{y}_7', 'delta_1d': r'\Delta y_t'}


# Vírgula decimal nos números das equações
def br(latex):
    return re.sub(r'(\d)\.(\d)', r'\1{,}\2', latex)


# Equações finais do Desafio A: Ridge escolhida e PG (uma por semente)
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
        # Nomes, laboratório e data com espaço entre eles, todos centralizados
        nomes = self.ph(s, 13)
        for idx, topo, alt in ((14, Inches(4.6), Inches(0.5)), (15, Inches(5.4), Inches(0.6))):
            ph = self.ph(s, idx)
            ph.left, ph.top, ph.width, ph.height = nomes.left, topo, nomes.width, alt
            ph.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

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
        # Cabeçalhos das duas colunas na mesma altura
        for idx in (1, 3):
            self.ph(s, idx).text_frame.vertical_anchor = MSO_ANCHOR.TOP
        self.itens(self.ph(s, 4).text_frame, dir_[1:], tam)
        self.rodape(s)

    # Slide de texto e fórmulas empilhados: tipo t para texto, tipo m para fórmula
    def matematica(self, titulo, blocos, tam_texto=20, tam_formula=26, legenda=None):
        s = self.p.slides.add_slide(self.L['Title Only'])
        s.shapes.title.text = titulo
        largura = self.p.slide_width - Inches(1.2)
        topo, limite = Inches(1.25), Inches(5.6 if legenda else 6.75)
        pecas = []
        for tipo, conteudo in blocos:
            if tipo == 't':
                linhas = 1 + len(conteudo) // 85
                pecas.append(('t', conteudo, Pt(tam_texto * 1.45 * linhas + 6)))
            else:
                img = imagem_formula(conteudo, tam_formula)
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
        if legenda:
            self.legenda(s, legenda)
        self.rodape(s)

    # Legenda com o significado de cada símbolo, logo acima do rodapé
    def legenda(self, s, itens):
        tb = s.shapes.add_textbox(Inches(0.6), Inches(5.7), self.p.slide_width - Inches(1.2), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.BOTTOM
        tf.text = 'Símbolos: ' + ';  '.join(itens) + '.'
        for r in tf.paragraphs[0].runs:
            r.font.size = Pt(14)
            r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    def tabela(self, titulo, cab, linhas, destaque=(), nota=None, larg=None, tam=15):
        s = self.p.slides.add_slide(self.L['Title Only'])
        s.shapes.title.text = titulo
        x, y, w = Emu(600000), Emu(1500000), self.p.slide_width - Emu(1200000)
        alturas = [Emu(380000) + Emu(260000) * max(str(v).count('\n') for v in row) for row in [cab] + linhas]
        h = sum(alturas)
        t = s.shapes.add_table(len(linhas) + 1, len(cab), x, y, w, h).table
        for i, a in enumerate(alturas):
            t.rows[i].height = a
        if larg:
            for j, l in enumerate(larg):
                t.columns[j].width = int(w * l / sum(larg))
        for i, row in enumerate([cab] + linhas):
            for j, v in enumerate(row):
                cel = t.cell(i, j)
                cel.text = str(v)
                cel.vertical_anchor = MSO_ANCHOR.MIDDLE
                for par in cel.text_frame.paragraphs:
                    par.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                    for r in par.runs:
                        r.font.size = Pt(tam)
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


def main():
    print('Equações simplificadas pelo SymPy (cerca de 20 s)...')
    eq_ridge_a, eqs_pg_a = equacoes_simbolicas_a()

    d = Deck()
    d.capa('Previsão e Reconstrução de Poluentes com Regressão Simbólica',
           'João Gabriel de Morais Bezerra\nBreno Ortiz Nalin', LAB)

    d.comparacao('Os Dois Desafios',
                 ['Desafio A: MP2,5 Diário', '>Série diária, 2018 a 2022 (1375 dias)',
                  '>Prever o dia seguinte só com o passado', '>MP2,5 faltante em 5,7% dos dias',
                  '>Vento faltante em blocos de até 55 dias'],
                 ['Desafio B: Lacunas Horárias', '>Seis poluentes, jun a ago de 2024 (1752 h)',
                  '>Preencher as horas sem medição', '>Cerca de 3% faltante, lacunas de até 6 h',
                  '>NO com 271 zeros'])

    # O problema
    d.matematica('Desafio A: O Problema', [
        ('t', 'Prever o MP2,5 de amanhã a partir do que foi medido até hoje:'),
        ('m', r'y_{t+1} = f(\mathbf{x}_t) + \varepsilon'),
        ('t', 'Entradas, todas do passado: MP2,5 de hoje, médias de 3 e 7 dias, variação de um dia, '
              'umidade e época do ano.'),
        ('t', 'Objetivo: encontrar a f que erra menos em dias que o modelo nunca viu.'),
    ], tam_texto=22, tam_formula=30,
       legenda=['yₜ₊₁: MP2,5 do dia seguinte (µg/m³)', 'xₜ: vetor de entradas conhecidas no dia t',
                'f: função que queremos encontrar', 'ε: erro que nenhum modelo explica'])
    d.matematica('Desafio B: O Problema', [
        ('t', 'Numa lacuna, partimos da interpolação linear e aprendemos uma correção:'),
        ('m', r'\hat{c}_t = \hat{c}^{lin}_t + g(\mathbf{x}_t)'),
        ('t', 'A correção g usa a hora do dia, o perfil horário típico, os outros poluentes '
              'e a posição dentro da lacuna.'),
        ('t', 'Como o valor real é desconhecido, escondemos blocos de 2 a 6 h já medidos '
              '(lacunas artificiais) e medimos o quanto recuperamos.'),
    ], tam_texto=22, tam_formula=30,
       legenda=['ĉₜ: valor reconstruído do poluente na hora t', 'ĉₜˡⁱⁿ: interpolação linear da lacuna na hora t',
                'g: correção aprendida', 'xₜ: vetor com o contexto da hora t'])

    d.tabela('Como Resolvemos',
             ['Desafio', 'Treino', 'Validação', 'Teste', 'Tempo de treino', 'Tempo de validação'],
             [['A (diário)', '1100 dias\n07/2018 a 07/2021', '8 janelas de 75 dias\ndentro do treino',
               '275 dias\n07/2021 a 04/2022', 'Ridge: < 0,01 s\nPG: cerca de 2 s', 'cerca de 1 min'],
              ['B (horário)', '48 dias (1152 h)\n11/06 a 28/07/2024', '10 dias (240 h)\n29/07 a 07/08/2024',
               '15 dias (360 h)\n08/08 a 22/08/2024', 'cerca de 5 s\n(6 poluentes)', 'cerca de 6 s']],
             larg=[1.5, 2.2, 2.2, 2.2, 1.8, 1.8], tam=14,
             nota=['Carregar, dividir no tempo sem embaralhar, ajustar só no treino, escolher na validação '
                   'e avaliar no teste com R², RMSE e MAPE.',
                   'No A, cada janela de validação é prevista por um modelo treinado com todos os dias anteriores; '
                   'no B, o modelo do teste é retreinado com treino + validação.',
                   'Tudo em um script (python desafio_pg.py, cerca de 2 min em 4 núcleos); a previsão leva cerca de 1 ms.'])

    # Os métodos
    d.matematica('Regressão Ridge', [
        ('t', 'Regressão linear com uma penalidade no tamanho dos coeficientes [1 a 6]:'),
        ('m', r'\min_\beta\ \|y - Z\beta\|^2 + \lambda\,\|\beta\|^2 \quad\Longrightarrow\quad \hat{\beta} = (Z^T Z + \lambda I)^{-1} Z^T y'),
        ('t', 'Usada nos dois desafios: no A, prevê o MP2,5 de amanhã; no B, prevê a correção da interpolação '
              'em cada hora escondida.'),
        ('t', 'Por quê: nos dois as entradas andam juntas. No A, o MP2,5 de hoje e a média de 3 dias têm correlação 0,82; '
              'no B, o MP2,5 e o MP10 da mesma hora também (0,82), assim como o NO₂ e o CO (0,82). '
              'A penalidade deixa os coeficientes estáveis.'),
        ('t', 'O λ é escolhido automaticamente por validação.'),
    ], tam_texto=22, tam_formula=26,
       legenda=['y: vetor com o alvo (no A, o MP2,5 de cada dia; no B, a correção de cada hora escondida)',
                'Z: matriz das entradas padronizadas (uma linha por dia no A e por hora no B)',
                'β: coeficientes (com chapéu, os estimados)', 'λ: peso da penalidade',
                '‖·‖²: soma dos quadrados', 'I: matriz identidade', 'ᵀ: transposta', '⁻¹: inversa'])

    d.topicos('Regressão Simbólica com PG', [
        'Regressão simbólica: descobrir a fórmula dos dados, e não só os coeficientes',
        'Programação genética (PG) é o método que busca a fórmula',
        'Cada candidato é uma equação em forma de árvore [7]',
        '>operações: soma, produto, divisão, max, min, raiz, log, tanh',
        'Evolução por 40 gerações no A e 30 no B: seleção, cruzamento e mutação',
        'Equações grandes são penalizadas: o resultado fica legível',
        'A PG busca a forma; os coeficientes saem por mínimos quadrados [8]',
        'Previsão final: mediana de 5 execuções no A e 3 no B'])

    d.topicos('Ridge + PG', [
        'Ridge: resolve a parte linear de forma exata e estável',
        'PG (regressão simbólica): procura a forma da relação, linear ou não',
        'Combinação: média simples das duas previsões [9, 10]',
        'Como os dois erram de jeitos diferentes, a média é mais estável',
        'Competem como candidatos; a validação decide qual entra'])

    d.topicos('Escolha do Modelo', [
        'Desafio A: 8 janelas no tempo, sempre treinando com o passado',
        'Regra de 1 erro padrão: entre modelos empatados, fica o mais simples [11]',
        '>PG com todas as entradas: menor erro (6,73), mas empatada',
        '>Ridge sem vento: 7,13, dentro do empate e mais simples: escolhida',
        'Desafio B: um método complexo só entra se reduzir o erro em 2% ou mais',
        'Regras fixadas antes de olhar o teste'], 20)

    # Resultados
    d.tabela('Desafio A: Resultados no Teste',
             ['Modelo', 'RMSE val', 'EP val', 'R² teste', 'RMSE teste', 'MAPE teste', 'RMSE picos'],
             [['Persistência', '7,975', '1,145', '0,496', '8,734', '43,2%', '15,5'],
              ['Ridge (sem vento), escolhida', '7,127', '0,911', '0,585', '7,925', '40,9%', '18,5'],
              ['PG (sem vento)', '7,118', '0,949', '0,557', '8,186', '42,2%', '20,1'],
              ['PG (memória 7d)', '6,962', '0,927', '0,569', '8,072', '41,2%', '19,8'],
              ['Média Ridge + PG (memória 7d)', '6,988', '0,923', '0,580', '7,967', '40,8%', '19,1'],
              ['PG (todas as entradas)', '6,729', '0,819', '0,533', '8,399', '39,9%', '21,4']],
             destaque=(1,), larg=[3.6, 1.2, 1.0, 1.1, 1.2, 1.2, 1.3], tam=13,
             nota=['Val: média das 8 janelas; EP: erro padrão; picos: dias com MP2,5 de pelo menos 33,1 µg/m³.',
                   'A Ridge supera a persistência; a PG que venceu a validação caiu no teste (sobreajuste).',
                   'Limitação: os picos do inverno seco de 2021 ficam subestimados.'])

    d.matematica('Desafio A: Ridge e PG', [
        ('t', 'Equações finais, simplificadas pelo SymPy. Ridge (a escolhida):'),
        ('m', r'\hat{y}_{t+1} = ' + eq_ridge_a),
        ('t', 'PG (duas execuções independentes chegaram a esta mesma equação):'),
        ('m', r'\hat{y}_{t+1} = ' + eqs_pg_a[0]),
        ('t', 'Mesma relação: umidade e verão reduzem; o MP2,5 de hoje acima do nível recente aumenta '
              '(na PG pela variação Δyₜ, na Ridge por yₜ menos a média de 3 dias).'),
        ('t', 'A PG podia usar funções não lineares e chegou a uma relação quase linear: isso reforça a escolha da Ridge.'),
    ], tam_texto=19, tam_formula=22,
       legenda=['ŷₜ₊₁: previsão do MP2,5 de amanhã (µg/m³)', 'yₜ: MP2,5 de hoje', 'ȳ₃: média dos últimos 3 dias',
                'Δyₜ: variação de ontem para hoje', 'UR: umidade relativa do ar',
                'cos φ e sin φ: época do ano (cos φ = 1 em janeiro, verão; -1 em julho, inverno)',
                'aₜ: dias desde a última medição', 'entradas padronizadas (média 0, desvio padrão 1)'])

    d.tabela('Desafio B: Resultados no Teste',
             ['Poluente', 'Escolhido', 'R²', 'RMSE', 'MAPE', 'RMSE da interpolação'],
             [['O₃', 'Média Ridge + PG', '0,932', '11,0', '35,2%', '19,1'],
              ['NO', 'Ridge', '0,746', '10,7', '134,1%', '20,2'],
              ['NO₂', 'Ridge', '0,830', '9,8', '26,4%', '16,9'],
              ['MP2,5', 'Média Ridge + PG', '0,814', '8,4', '28,1%', '10,1'],
              ['MP10', 'Média Ridge + PG', '0,843', '32,1', '23,8%', '37,6'],
              ['CO', 'Ridge', '0,831', '159,0', '31,7%', '342,2']],
             destaque=(0, 3, 4), larg=[1.4, 2.6, 1.1, 1.1, 1.2, 2.4],
             nota=['Em todos os poluentes o erro cai bastante em relação à interpolação linear.',
                   'MAPE do NO alto por causa dos zeros e valores perto de zero; o R² de 0,746 mostra que funciona.',
                   '324 horas vazias preenchidas; cada valor indica o método usado.'])

    d.comparacao('Desafio B: O Que Aprendemos',
                 ['Sentido Físico', '>O₃: a correção diminui com o NO, que consome ozônio',
                  '>MP2,5: acompanha o MP10 e o CO, das mesmas fontes',
                  '>Outros poluentes da mesma hora são a melhor pista'],
                 ['Cuidados', '>NO: MAPE alto por causa dos zeros, mas R² de 0,75',
                  '>Lacunas artificiais com o tamanho das reais (2 a 6 h)',
                  '>Ajuste final com a série inteira'])

    d.topicos('Conclusões', [
        'Os dois desafios viraram uma busca pela função que erra menos',
        'Ridge: solução direta e estável; PG: equações legíveis',
        'Desafio A: a Ridge vence e a PG redescobre a mesma relação',
        'Desafio B: a média Ridge + PG é a melhor em O₃, MP2,5 e MP10',
        'Código: github.com/joaobezcerra/Desafio-Ev'], 20)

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

    # Extra: comparação com gradient boosting (números de apresentacao/comparacao_lightgbm.py)
    d.tabela('Extra: LightGBM no Desafio A',
             ['Modelo no teste', 'R²', 'RMSE', 'MAPE'],
             [['Ridge (sem vento), nossa escolhida', '0,585', '7,93', '40,9%'],
              ['LightGBM, só entradas sem vento', '0,444', '9,17', '40,4%'],
              ['LightGBM, todas as entradas', '0,515', '8,57', '35,1%'],
              ['LightGBM, todas + lags + dia da semana', '0,521', '8,51', '35,2%']],
             destaque=(0,), larg=[4.8, 1.5, 1.5, 1.5],
             nota=['LightGBM com configuração padrão, sem ajuste fino; mesmas entradas e mesmo corte de teste.',
                   'A Ridge vence em R² e RMSE; o boosting só ganha no MAPE.',
                   'Árvores não preveem acima do que viram no treino, e o teste tem os picos do inverno seco.'])

    d.tabela('Extra: LightGBM no Desafio B',
             ['Poluente', 'Nosso RMSE', 'RMSE LightGBM', 'A validação escolheria?'],
             [['O₃', '11,04', '8,87', 'sim'],
              ['NO', '10,70', '8,35', 'sim'],
              ['NO₂', '9,82', '9,28', 'sim'],
              ['MP2,5', '8,40', '9,40', 'não'],
              ['MP10', '32,14', '32,21', 'sim (empata no teste)'],
              ['CO', '159,0', '172,3', 'não (ganho abaixo de 2%)']],
             destaque=(0, 1, 2), larg=[1.6, 2.2, 2.4, 3.6],
             nota=['LightGBM no lugar da Ridge e da PG como correção da interpolação, nas mesmas lacunas artificiais.',
                   'Seria melhor nos gases (O₃, NO e NO₂) e pior em MP2,5 e CO.'])

    destino = PASTA / 'Desafio_EV_PG.pptx'
    d.p.save(destino)
    print('Salvo em', destino, 'com', len(d.p.slides), 'slides')


if __name__ == '__main__':
    main()
