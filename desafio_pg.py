# Desafios A e B com programação genética (PG).
# Uso: python desafio_pg.py  (só NumPy e Pandas; cerca de 2 min)
# Etapas: carregar, explorar, dividir, ajustar no treino, avaliar (R², RMSE, MAPE).
# Teste interno: último trecho da série do desafio. Teste oficial: dados novos do organizador.
# Os notebooks DesafioA.ipynb e DesafioB.ipynb chamam as mesmas funções, etapa por etapa.
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from gp import ConjuntoPG

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / 'dados'
SAIDA = PASTA / 'resultados'
SAIDA.mkdir(exist_ok=True)
RELATORIO = []


# Utilidades

# R², RMSE e MAPE (MAPE só onde o observado é > 0)
def metricas(obs, est):
    obs, est = np.asarray(obs, float), np.asarray(est, float)
    ok = np.isfinite(obs) & np.isfinite(est)
    obs, est = obs[ok], est[ok]
    erro = est - obs
    pos = obs > 0
    return {'n': len(obs),
            'R²': 1 - np.sum(erro**2) / np.sum((obs - obs.mean())**2),
            'RMSE': np.sqrt(np.mean(erro**2)),
            'MAPE (%)': 100 * np.mean(np.abs(erro[pos] / obs[pos]))}


# Maior sequência de faltantes seguidos
def maior_lacuna(falta):
    falta = falta.astype(bool)
    if not falta.any():
        return 0
    return int(falta.groupby((~falta).cumsum()).sum().max())


# Faltantes, maior lacuna, zeros e estatísticas de cada coluna
def resumo(df, unidade):
    return pd.DataFrame({'faltantes': df.isna().sum(),
                         '% faltante': 100 * df.isna().mean(),
                         f'maior lacuna ({unidade})': df.isna().apply(maior_lacuna),
                         'zeros': (df == 0).sum(),
                         'média': df.mean(), 'desvio': df.std(),
                         'mín': df.min(), 'máx': df.max()})


# Intervalos distintos entre registros, em horas (um só valor = série regular)
def intervalos_h(index):
    return sorted({int(t.total_seconds() // 3600) for t in index.to_series().diff().dropna()})


# Tabela em markdown para o relatório
def tabela_md(df, nd=3):
    cab = [df.index.name or ''] + [str(c) for c in df.columns]
    linhas = ['| ' + ' | '.join(cab) + ' |', '|' + '---|' * len(cab)]
    for idx, row in df.iterrows():
        cel = [str(idx)]
        for v in row:
            if isinstance(v, (float, np.floating)):
                cel.append(str(int(v)) if float(v).is_integer() and abs(v) >= 2 else f'{v:.{nd}f}')
            else:
                cel.append(str(v))
        linhas.append('| ' + ' | '.join(cel) + ' |')
    return '\n'.join(linhas)


# Mostra na tela e guarda no relatório
def secao(titulo, df=None, texto=None, nd=3):
    print(f'\n{titulo}')
    RELATORIO.append(f'\n### {titulo}\n')
    if texto:
        print(texto)
        RELATORIO.append(texto + '\n')
    if df is not None:
        print(df.round(nd).to_string())
        RELATORIO.append(tabela_md(df, nd) + '\n')


# Ridge: preenche faltantes, padroniza e escolhe alpha por leave-one-out
class Ridge:
    def __init__(self, alphas=(0.01, 0.1, 1, 10, 100)):
        self.alphas = alphas

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float)
        med = np.nanmedian(X, 0)
        self.med = np.where(np.isnan(med), 0, med)
        X = np.where(np.isnan(X), self.med, X)
        self.mu, sd = X.mean(0), X.std(0)
        self.sd = np.where(sd > 0, sd, 1)
        Z = (X - self.mu) / self.sd
        self.b0 = y.mean()
        yc = y - self.b0
        U, s, Vt = np.linalg.svd(Z, full_matrices=False)
        Uy = U.T @ yc
        melhor = np.inf
        for a in self.alphas:
            w = Vt.T @ (s / (s**2 + a) * Uy)
            h = (U**2 * (s**2 / (s**2 + a))).sum(1)
            loo = np.mean(((yc - Z @ w) / (1 - h))**2)
            if loo < melhor:
                melhor, self.w, self.alpha = loo, w, a
        return self

    def predict(self, X):
        X = np.where(np.isnan(np.asarray(X, float)), self.med, X)
        return self.b0 + ((X - self.mu) / self.sd) @ self.w

    # Equação com as entradas padronizadas z
    def expressao(self, nomes):
        termos = ' '.join(f'{w:+.3g}*z({n})' for w, n in zip(self.w, nomes))
        return f'{self.b0:.4g} {termos}'


# Desafio A: MP2,5 de amanhã

SEM_VENTO = ['ultimo_mp25', 'media_3d', 'idade_leitura', 'ur', 'sen_ano', 'cos_ano']
MEMORIA = SEM_VENTO + ['media_7d', 'delta_1d']
TODAS = MEMORIA + ['vel_vento', 'sen_dir', 'cos_dir', 'temp', 'pres', 'rad', 'chuva', 'alt_cl']
COLUNAS_PG = {'PG (sem vento)': SEM_VENTO, 'PG (memória 7d)': MEMORIA, 'PG (todas as entradas)': TODAS}
# Do mais simples ao mais complexo (ordem usada na regra de escolha)
MODELOS_A = ['Persistência', 'Ridge (sem vento)', 'PG (sem vento)', 'PG (memória 7d)',
             'Média Ridge + PG (memória 7d)', 'PG (todas as entradas)']
PG_A = dict(populacao=500, geracoes=40, prof_max=5, parcimonia=2e-3)
N_JANELAS = 8


def carregar_a():
    c = pd.read_csv(DADOS / 'pm25_diário.csv', parse_dates=['data'], index_col='data')
    return c[['mp25', 'temp', 'ur', 'pres', 'vel_vento', 'dir_vento', 'rad', 'chuva', 'alt_cl']]


# Entradas do dia seguinte: tudo deslocado 1 dia (só passado)
def montar_entradas(c):
    y_ant = c['mp25'].shift()
    dias = pd.Series(np.arange(len(c)), index=c.index)
    met = c[['temp', 'ur', 'pres', 'vel_vento', 'dir_vento', 'rad', 'chuva', 'alt_cl']].shift()
    fase = 2 * np.pi * (c.index.dayofyear - 1) / 365.25
    ang = np.deg2rad(met['dir_vento'])
    X = pd.DataFrame({
        'ultimo_mp25': y_ant.ffill(),
        'media_3d': y_ant.rolling(3, min_periods=1).mean(),
        'idade_leitura': dias - dias.where(y_ant.notna()).ffill() + 1,
        'ur': met['ur'],
        'sen_ano': np.sin(fase),
        'cos_ano': np.cos(fase),
        'media_7d': y_ant.rolling(7, min_periods=1).mean(),
        'delta_1d': y_ant.ffill() - y_ant.shift().ffill(),
        'vel_vento': met['vel_vento'],
        'sen_dir': np.sin(ang),
        'cos_dir': np.cos(ang),
        'temp': met['temp'],
        'pres': met['pres'],
        'rad': met['rad'],
        'chuva': met['chuva'],
        'alt_cl': met['alt_cl'],
    }, index=c.index)
    return X[TODAS]


# Ajusta um modelo e devolve a função de previsão
def treinar_a(nome, x, y):
    if nome == 'Persistência':
        # Amanhã = último valor medido
        mediana = y.median()
        return lambda novo: novo['ultimo_mp25'].fillna(mediana).to_numpy()

    if nome == 'Ridge (sem vento)':
        ridge = Ridge().fit(x[SEM_VENTO].to_numpy(), y.to_numpy())
        return lambda novo: np.maximum(0, ridge.predict(novo[SEM_VENTO].to_numpy()))

    if nome in COLUNAS_PG:
        cols = COLUNAS_PG[nome]
        pg = ConjuntoPG(n=5, nomes=cols, **PG_A).fit(x[cols].to_numpy(), y.to_numpy())
        return lambda novo: np.maximum(0, pg.predict(novo[cols].to_numpy()))

    # Média das previsões da Ridge e da PG (memória 7d)
    ridge = treinar_a('Ridge (sem vento)', x, y)
    pg = treinar_a('PG (memória 7d)', x, y)
    return lambda novo: (ridge(novo) + pg(novo)) / 2


# Janelas cronológicas dentro dos 80% iniciais
def janelas_a(corte):
    bordas = np.linspace(500, corte, N_JANELAS + 1, dtype=int)
    return list(zip(bordas[:-1], bordas[1:]))


# Treina com tudo antes de cada janela e avalia na janela
def validar_a(X, y, corte):
    linhas = []
    for nome in MODELOS_A:
        for i, j in janelas_a(corte):
            ok = y.iloc[:i].notna()
            prever = treinar_a(nome, X.iloc[:i][ok], y.iloc[:i][ok])
            linhas.append({'modelo': nome, 'janela': str(y.index[i].date()),
                           **metricas(y.iloc[i:j], prever(X.iloc[i:j]))})
    return pd.DataFrame(linhas)


# Regra de 1 erro padrão: o modelo mais simples com RMSE até o melhor + 1 EP
def escolher_a(cv):
    val = cv.groupby('modelo', sort=False).agg(**{
        'R²': ('R²', 'mean'), 'RMSE': ('RMSE', 'mean'),
        'EP RMSE': ('RMSE', 'sem'), 'MAPE (%)': ('MAPE (%)', 'mean')})
    melhor = val['RMSE'].idxmin()
    limite = val.loc[melhor, 'RMSE'] + val.loc[melhor, 'EP RMSE']
    escolhido = next(m for m in MODELOS_A if val.loc[m, 'RMSE'] <= limite)
    return val, escolhido, limite


# Treina com os 80% iniciais e avalia nos 20% finais (geral e nos picos)
def testar_a(X, y, corte, escolhido):
    ok = y.iloc[:corte].notna()
    x_treino, y_treino = X.iloc[:corte][ok], y.iloc[:corte][ok]
    p90 = y_treino.quantile(0.9)
    prev = pd.DataFrame({'observado': y.iloc[corte:]})
    pico = prev['observado'] >= p90
    linhas = {}
    for nome in MODELOS_A:
        prev[nome] = treinar_a(nome, x_treino, y_treino)(X.iloc[corte:])
        erro = prev[nome] - prev['observado']
        linhas[nome] = {**metricas(prev['observado'], prev[nome]),
                        'RMSE picos': np.sqrt(np.mean(erro[pico]**2)),
                        'viés picos': erro[pico].mean()}
    teste = pd.DataFrame(linhas).T
    teste['escolhido'] = np.where(teste.index == escolhido, 'sim', '')
    teste.index.name = 'modelo'
    return teste, prev, p90


# Equações da Ridge e dos programas da PG (memória 7d), treinados nos 80% iniciais
def equacoes_a(X, y, corte):
    ok = y.iloc[:corte].notna()
    x, alvo = X.iloc[:corte][ok], y.iloc[:corte][ok].to_numpy()
    ridge = Ridge().fit(x[SEM_VENTO].to_numpy(), alvo)
    pg = ConjuntoPG(n=5, nomes=MEMORIA, **PG_A).fit(x[MEMORIA].to_numpy(), alvo)
    linhas = [f'Ridge (sem vento): MP2,5(amanhã) = {ridge.expressao(SEM_VENTO)}']
    linhas += [f'PG semente {s} ({n} nós): MP2,5(amanhã) = {e}'
               for s, (_, n, e) in enumerate(pg.expressoes())]
    return linhas


# Teste oficial do organizador: dias novos (22/04/2022 em diante), nunca vistos na escolha.
# Treina com os 1375 dias do desafio e usa o modelo já escolhido na validação.
def testar_oficial_a(escolhido):
    c = carregar_a()
    novo = pd.read_csv(DADOS / 'teste_pm25_diário.csv', parse_dates=['data'], index_col='data')[c.columns]
    tudo = pd.concat([c, novo])
    return testar_a(montar_entradas(tudo), tudo['mp25'], len(c), escolhido)


def desafio_a():
    RELATORIO.append('\n## Desafio A: previsão diária de MP2,5 (D+1)\n')

    # 1. Carregar
    c = carregar_a()
    y = c['mp25']
    corte = int(0.8 * len(c))

    # 2. Explorar séries e faltantes
    secao('A.1 Séries e faltantes', resumo(c, 'dias'), nd=2, texto=(
        f'{len(c)} dias de {c.index[0].date()} a {c.index[-1].date()}; intervalo entre registros '
        f'(h): {intervalos_h(c.index)}. MP2,5 medido em {y.count()} dias. '
        f'Teste interno (20% finais) a partir de {c.index[corte].date()}.'))

    # 3. Dividir e 4. ajustar: validação cronológica nos 80% iniciais
    X = montar_entradas(c)
    cv = validar_a(X, y, corte)
    val, escolhido, limite = escolher_a(cv)
    secao(f'A.2 Validação cronológica (média de {N_JANELAS} janelas, modelos do mais simples ao mais complexo)',
          val, texto=(f'Regra de 1 erro padrão: o mais simples com RMSE médio até {limite:.3f}. '
                      f'Escolhido antes do teste: **{escolhido}**.'))
    por_janela = cv.pivot(index='janela', columns='modelo', values='RMSE')[MODELOS_A]
    secao('A.3 RMSE por janela de validação', por_janela, nd=2)

    # 5. Avaliar no teste
    teste, prev, p90 = testar_a(X, y, corte, escolhido)
    secao('A.4 Teste interno (20% finais, só dias com MP2,5 medido)', teste,
          texto=f'Pico = dia com MP2,5 de pelo menos {p90:.1f} µg/m³ (percentil 90 do treino).')
    prev.to_csv(SAIDA / 'A_previsoes_teste.csv')

    eqs = '\n'.join(f'- `{e}`' for e in equacoes_a(X, y, corte))
    secao('A.5 Equações (Ridge e os 5 programas da PG; entradas padronizadas)', texto=eqs)

    # 6. Teste oficial (dados novos do organizador)
    oficial, prev_of, p90_of = testar_oficial_a(escolhido)
    secao('A.6 Teste oficial (22/04/2022 a 31/03/2023; treino com todos os 1375 dias)', oficial,
          texto=f'Modelo escolhido na validação, antes de ver estes dados: **{escolhido}**. '
                f'Pico = MP2,5 de pelo menos {p90_of:.1f} µg/m³.')
    prev_of.to_csv(SAIDA / 'A_previsoes_teste_oficial.csv')


# Desafio B: preencher lacunas horárias

POL = ['o3', 'no', 'no2', 'mp25', 'mp10', 'co']
METODOS_B = ['Perfil', 'Linear', 'Ridge', 'PG', 'Média Ridge + PG']
COMPLEXOS_B = ['Ridge', 'PG', 'Média Ridge + PG']
PG_B = dict(populacao=400, geracoes=30, prof_max=5, parcimonia=2e-3)
CORTE_VAL, CORTE_TESTE = 1152, 1392


def carregar_b():
    return pd.read_csv(DADOS / 'poluentes_horário.csv', parse_dates=['data'], index_col='data')[POL]


# Esconde blocos de 2 a 6 h (~5% de cada série); NO e NO2 somem juntos
def mascarar(base, seed, frac=0.05):
    rng = np.random.default_rng(seed)
    m = np.zeros(base.shape, dtype=bool)
    cols = list(base.columns)
    for col in ['o3', 'no', 'mp25', 'mp10', 'co']:
        k = cols.index(col)
        obs = base[col].notna().to_numpy()
        while m[:, k].sum() < frac * obs.sum():
            L = int(rng.integers(2, 7))
            i = int(rng.integers(1, len(base) - L - 1))
            # Só esconde onde há medição antes, durante e depois
            if obs[i - 1:i + L + 1].all() and not m[i - 1:i + L + 1, k].any():
                m[i:i + L, k] = True
    m = pd.DataFrame(m, index=base.index, columns=cols)
    m['no2'] = m['no'] & base['no2'].notna()
    return m


# Entradas para corrigir a interpolação linear de um poluente
def entradas(vis, col, perfil):
    h = vis.index.hour
    x = pd.DataFrame(index=vis.index)
    x['linear'] = vis[col].interpolate(limit_direction='both')
    x['perfil'] = perfil[col].to_numpy()[h]
    x['sen_h'] = np.sin(2 * np.pi * h / 24)
    x['cos_h'] = np.cos(2 * np.pi * h / 24)
    # Horas desde a última e até a próxima medição
    obs = vis[col].notna().to_numpy()
    idx = np.arange(len(vis))
    ant = pd.Series(np.where(obs, idx, np.nan)).ffill().to_numpy()
    prox = pd.Series(np.where(obs, idx, np.nan)).bfill().to_numpy()
    x['h_desde'] = np.nan_to_num(idx - ant, nan=0)
    x['h_ate'] = np.nan_to_num(prox - idx, nan=0)
    # Outros poluentes na mesma hora
    for outro in POL:
        if outro != col:
            x[outro] = vis[outro].interpolate(limit_direction='both')
    return x


# Treina Ridge e PG para prever o erro da interpolação linear
def treinar(treino, sorteios=10):
    perfil = treino.groupby(treino.index.hour).mean()
    modelos = {}
    for col in POL:
        xs, ys = [], []
        for s in range(sorteios):
            m = mascarar(treino, seed=100 + s)
            x = entradas(treino.mask(m), col, perfil)[m[col]]
            xs.append(x)
            ys.append(treino[col][m[col]] - x['linear'])
        xs, ys = pd.concat(xs), pd.concat(ys)
        modelos[col] = {
            'Ridge': Ridge().fit(xs.to_numpy(), ys.to_numpy()),
            'PG': ConjuntoPG(n=3, nomes=list(xs.columns), **PG_B).fit(xs.to_numpy(), ys.to_numpy()),
        }
    return modelos, perfil


# Estimativa de cada método para um poluente
def prever(vis, col, modelos, perfil):
    x = entradas(vis, col, perfil)
    ridge = (x['linear'] + modelos[col]['Ridge'].predict(x.to_numpy())).clip(lower=0)
    pg = (x['linear'] + modelos[col]['PG'].predict(x.to_numpy())).clip(lower=0)
    return {'Perfil': x['perfil'], 'Linear': x['linear'], 'Ridge': ridge, 'PG': pg,
            'Média Ridge + PG': (ridge + pg) / 2}


# Treina no período de treino e mede o erro em lacunas artificiais da avaliação
def avaliar(treino, aval, reps=20, seed=0):
    modelos, perfil = treinar(treino)
    linhas = []
    for r in range(reps):
        m = mascarar(aval, seed=seed + r)
        vis = aval.mask(m)
        for col in POL:
            for metodo, p in prever(vis, col, modelos, perfil).items():
                linhas.append(pd.DataFrame({'poluente': col, 'método': metodo,
                                            'obs': aval[col][m[col]], 'est': p[m[col]]}))
    res = pd.concat(linhas)
    return pd.DataFrame([{'poluente': c, 'método': mt, **metricas(g['obs'], g['est'])}
                         for (c, mt), g in res.groupby(['poluente', 'método'], sort=False)])


# Por poluente: método complexo só se ganhar 2% ou mais de RMSE sobre o melhor simples
def escolher_b(val):
    escolha, linhas = {}, []
    for col in POL:
        rmse = val[val['poluente'] == col].set_index('método')['RMSE']
        simples = rmse[['Perfil', 'Linear']].idxmin()
        complexo = rmse[COMPLEXOS_B].idxmin()
        ganho = 100 * (1 - rmse[complexo] / rmse[simples])
        escolha[col] = complexo if ganho >= 2 else simples
        linhas.append({'poluente': col, **{m: rmse[m] for m in METODOS_B},
                       'ganho (%)': ganho, 'escolhido': escolha[col]})
    return pd.DataFrame(linhas).set_index('poluente'), escolha


# Uma métrica do teste em formato poluente x método
def tabela_teste_b(teste, escolha, metrica):
    tab = teste.pivot(index='poluente', columns='método', values=metrica).reindex(index=POL, columns=METODOS_B)
    tab['escolhido'] = [escolha[p] for p in tab.index]
    return tab


# Teste oficial do organizador: valor verdadeiro das horas realmente vazias da série
def testar_oficial_b(d):
    verdade = pd.read_csv(DADOS / 'teste_poluentes_horário.csv', parse_dates=['data'])
    modelos, perfil = treinar(d)
    linhas = []
    for col in POL:
        falta = d[col].isna()
        obs = verdade[verdade['poluente'] == col].set_index('data')['valor'].reindex(d.index[falta])
        for metodo, p in prever(d, col, modelos, perfil).items():
            linhas.append({'poluente': col, 'método': metodo, **metricas(obs.to_numpy(), p[falta].to_numpy())})
    return pd.DataFrame(linhas)


# Treina com a série inteira e preenche só as horas vazias
def reconstruir_b(d, escolha):
    modelos, perfil = treinar(d)
    completo = d.copy()
    origem = pd.DataFrame('', index=d.index, columns=[c + '_metodo' for c in POL])
    for col in POL:
        falta = d[col].isna()
        completo.loc[falta, col] = prever(d, col, modelos, perfil)[escolha[col]][falta]
        origem.loc[falta, col + '_metodo'] = escolha[col]
    return completo.join(origem), modelos


def desafio_b():
    RELATORIO.append('\n## Desafio B: reconstrução de lacunas horárias\n')

    # 1. Carregar e 2. explorar
    d = carregar_b()
    secao('B.1 Séries e faltantes', resumo(d, 'h'), nd=2, texto=(
        f'{len(d)} horas de {d.index[0]} a {d.index[-1]}; intervalo entre registros (h): '
        f'{intervalos_h(d.index)}. Treino até a hora {CORTE_VAL}, validação da hora {CORTE_VAL} '
        f'à {CORTE_TESTE} e teste da hora {CORTE_TESTE} ao fim.'))

    # 3. Dividir e 4. ajustar: escolha do método na validação
    val = avaliar(d.iloc[:CORTE_VAL], d.iloc[CORTE_VAL:CORTE_TESTE], seed=1000)
    tab, escolha = escolher_b(val)
    secao('B.2 Validação (RMSE nas horas escondidas; complexo só entra se ganhar 2% ou mais)', tab)

    # 5. Avaliar no teste
    teste = avaliar(d.iloc[:CORTE_TESTE], d.iloc[CORTE_TESTE:], seed=2000)
    teste['escolhido'] = np.where(teste['método'] == teste['poluente'].map(escolha), 'sim', '')
    teste.to_csv(SAIDA / 'B_metricas_teste.csv', index=False)
    for metrica in ['R²', 'RMSE', 'MAPE (%)']:
        secao(f'B.3 Teste interno, {metrica}', tabela_teste_b(teste, escolha, metrica))

    # Teste oficial: as 324 horas vazias de verdade, com o valor real do organizador
    oficial = testar_oficial_b(d)
    oficial['escolhido'] = np.where(oficial['método'] == oficial['poluente'].map(escolha), 'sim', '')
    oficial.to_csv(SAIDA / 'B_metricas_teste_oficial.csv', index=False)
    for metrica in ['R²', 'RMSE', 'MAPE (%)']:
        secao(f'B.4 Teste oficial (horas vazias da série), {metrica}', tabela_teste_b(oficial, escolha, metrica))

    # Série completa
    completo, modelos = reconstruir_b(d, escolha)
    completo.to_csv(SAIDA / 'B_poluentes_reconstruidos.csv')
    eqs = '\n'.join(f'- {col}: `correção = {modelos[col]["PG"].modelos[0].expressao()}`' for col in POL)
    secao('B.5 Série completa e programas evoluídos (1ª semente; correção somada à interpolação linear)',
          texto=(f'{int(d.isna().sum().sum())} valores preenchidos; faltantes restantes: '
                 f'{int(completo[POL].isna().sum().sum())}.\n\n' + eqs))


if __name__ == '__main__':
    t0 = perf_counter()
    desafio_a()
    desafio_b()
    texto = '# Resultados (gerado por desafio_pg.py)\n' + '\n'.join(RELATORIO)
    (SAIDA / 'resultados.md').write_text(texto, encoding='utf-8')
    print(f'\nTempo total: {perf_counter() - t0:.0f}s. Saídas em resultados/')
