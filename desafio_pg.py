# Desafios A e B com programação genética (PG).
# Uso: python desafio_pg.py  (só NumPy e Pandas; cerca de 1 min)
# Etapas: carregar, explorar, dividir, ajustar no treino, avaliar (R², RMSE, MAPE).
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


# Desafio A: MP2,5 de amanhã

SEM_VENTO = ['ultimo_mp25', 'media_3d', 'idade_leitura', 'ur', 'sen_ano', 'cos_ano']
MEMORIA = SEM_VENTO + ['media_7d', 'delta_1d']
TODAS = MEMORIA + ['vel_vento', 'sen_dir', 'cos_dir', 'temp', 'pres', 'rad', 'chuva', 'alt_cl']
COLUNAS_PG = {'PG (sem vento)': SEM_VENTO, 'PG (memória 7d)': MEMORIA, 'PG (todas as entradas)': TODAS}
MODELOS_A = ['Persistência', 'Ridge (sem vento)', 'PG (sem vento)', 'PG (memória 7d)',
             'PG (todas as entradas)', 'Ridge + PG no resíduo']
PG_A = dict(populacao=500, geracoes=40, prof_max=5, parcimonia=2e-3)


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

    # Híbrido: Ridge + PG treinada no resíduo da Ridge
    ridge = Ridge().fit(x[SEM_VENTO].to_numpy(), y.to_numpy())
    residuo = y.to_numpy() - ridge.predict(x[SEM_VENTO].to_numpy())
    pg = ConjuntoPG(n=5, nomes=MEMORIA, **{**PG_A, 'parcimonia': 5e-3}).fit(x[MEMORIA].to_numpy(), residuo)
    return lambda novo: np.maximum(0, ridge.predict(novo[SEM_VENTO].to_numpy())
                                   + pg.predict(novo[MEMORIA].to_numpy()))


def desafio_a():
    RELATORIO.append('\n## Desafio A: previsão diária de MP2,5 (D+1)\n')

    # 1. Carregar
    c = pd.read_csv(DADOS / 'pm25_diário.csv', parse_dates=['data'], index_col='data')
    c = c[['mp25', 'temp', 'ur', 'pres', 'vel_vento', 'dir_vento', 'rad', 'chuva', 'alt_cl']]
    y = c['mp25']
    corte = int(0.8 * len(c))

    # 2. Explorar séries e faltantes
    passos = c.index.to_series().diff().dropna().value_counts()
    exp = pd.DataFrame({'faltantes': c.isna().sum(),
                        '% faltante': 100 * c.isna().mean(),
                        'maior lacuna (dias)': c.isna().apply(maior_lacuna),
                        'média': c.mean(), 'desvio': c.std(), 'mín': c.min(), 'máx': c.max()})
    exp.index.name = 'coluna'
    secao('A.1 Séries e faltantes', exp, nd=2, texto=(
        f'{len(c)} dias de {c.index[0].date()} a {c.index[-1].date()}; passo temporal: '
        f'{ {f"{t.days} d": int(v) for t, v in passos.items()} }. MP2,5 medido em {y.count()} dias. '
        f'Teste (20% finais) a partir de {c.index[corte].date()}.'))

    X = montar_entradas(c)

    # 3. Dividir: 4 janelas cronológicas dentro dos 80% iniciais (validação)
    bordas = np.linspace(500, corte, 5, dtype=int)
    janelas = list(zip(bordas[:-1], bordas[1:]))

    # 4. Ajustar no passado e avaliar na janela seguinte
    linhas = []
    for nome in MODELOS_A:
        t0 = perf_counter()
        for i, j in janelas:
            ok = y.iloc[:i].notna()
            prever = treinar_a(nome, X.iloc[:i][ok], y.iloc[:i][ok])
            linhas.append({'modelo': nome, **metricas(y.iloc[i:j], prever(X.iloc[i:j]))})
        print(f'  validação {nome}: {perf_counter() - t0:.1f}s')

    # Escolha: menor RMSE médio na validação
    val = pd.DataFrame(linhas).groupby('modelo', sort=False)[['R²', 'RMSE', 'MAPE (%)']].mean()
    val = val.sort_values('RMSE')
    escolhido = val.index[0]
    secao('A.2 Validação cronológica (média de 4 janelas do desenvolvimento)', val,
          texto=f'Escolhido na validação, antes do teste: **{escolhido}**.')

    # 5. Teste final: treina com os 80% e avalia nos 20% finais
    ok = y.iloc[:corte].notna()
    x_treino, y_treino = X.iloc[:corte][ok], y.iloc[:corte][ok]
    prev = pd.DataFrame({'observado': y.iloc[corte:]})
    teste = {}
    for nome in MODELOS_A:
        prev[nome] = treinar_a(nome, x_treino, y_treino)(X.iloc[corte:])
        teste[nome] = metricas(prev['observado'], prev[nome])
    teste = pd.DataFrame(teste).T
    teste['escolhido'] = np.where(teste.index == escolhido, 'sim', '')
    teste.index.name = 'modelo'
    secao('A.3 Teste final (20% finais, só dias com MP2,5 medido)', teste)
    prev.to_csv(SAIDA / 'A_previsoes_teste.csv')

    # Equações encontradas pela PG
    cols = COLUNAS_PG.get(escolhido, TODAS)
    pg = ConjuntoPG(n=5, nomes=cols, **PG_A).fit(x_treino[cols].to_numpy(), y_treino.to_numpy())
    eqs = '\n'.join(f'- (aptidão {a:.3f}, {n} nós) `MP2,5(amanhã) = {e}`' for a, n, e in pg.expressoes())
    secao('A.4 Programas evoluídos (PG, 5 sementes; previsão = mediana)', texto=eqs)


# Desafio B: preencher lacunas horárias

POL = ['o3', 'no', 'no2', 'mp25', 'mp10', 'co']
PG_B = dict(populacao=400, geracoes=30, prof_max=5, parcimonia=2e-3)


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


# Estimativa dos 4 métodos para um poluente
def prever(vis, col, modelos, perfil):
    x = entradas(vis, col, perfil)
    return {'Perfil': x['perfil'],
            'Linear': x['linear'],
            'Ridge': (x['linear'] + modelos[col]['Ridge'].predict(x.to_numpy())).clip(lower=0),
            'PG': (x['linear'] + modelos[col]['PG'].predict(x.to_numpy())).clip(lower=0)}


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


def desafio_b():
    RELATORIO.append('\n## Desafio B: reconstrução de lacunas horárias\n')

    # 1. Carregar
    d = pd.read_csv(DADOS / 'poluentes_horário.csv', parse_dates=['data'], index_col='data')[POL]

    # 2. Explorar séries e faltantes
    passos = d.index.to_series().diff().dropna().value_counts()
    exp = pd.DataFrame({'faltantes': d.isna().sum(),
                        '% faltante': 100 * d.isna().mean(),
                        'maior lacuna (h)': d.isna().apply(maior_lacuna),
                        'zeros': (d == 0).sum(),
                        'média': d.mean(), 'desvio': d.std()})
    exp.index.name = 'poluente'
    secao('B.1 Séries e faltantes', exp, nd=2, texto=(
        f'{len(d)} horas de {d.index[0]} a {d.index[-1]}; passo: '
        f'{ {f"{int(t.total_seconds() // 3600)} h": int(v) for t, v in passos.items()} }. '
        'Treino até a hora 1152, validação da hora 1152 à 1392 e teste da hora 1392 ao fim.'))

    # 3. Dividir e 4. ajustar/avaliar na validação
    corte_val, corte_teste = 1152, 1392
    t0 = perf_counter()
    val = avaliar(d.iloc[:corte_val], d.iloc[corte_val:corte_teste], seed=1000)
    print(f'  validação B: {perf_counter() - t0:.1f}s')

    # Escolha: Ridge/PG só se ganhar 2% ou mais de RMSE sobre o melhor simples
    escolha, tab = {}, []
    for col in POL:
        t = val[val['poluente'] == col].set_index('método')['RMSE']
        simples = t[['Perfil', 'Linear']].idxmin()
        complexo = t[['Ridge', 'PG']].idxmin()
        ganho = 100 * (1 - t[complexo] / t[simples])
        escolha[col] = complexo if ganho >= 2 else simples
        tab.append({'poluente': col, 'RMSE Perfil': t['Perfil'], 'RMSE Linear': t['Linear'],
                    'RMSE Ridge': t['Ridge'], 'RMSE PG': t['PG'],
                    'ganho vs simples (%)': ganho, 'escolhido': escolha[col]})
    secao('B.2 Validação (RMSE nas horas escondidas; complexo só entra se ganhar 2% ou mais)',
          pd.DataFrame(tab).set_index('poluente'))

    # 5. Teste final
    t0 = perf_counter()
    teste = avaliar(d.iloc[:corte_teste], d.iloc[corte_teste:], seed=2000)
    print(f'  teste B: {perf_counter() - t0:.1f}s')
    teste['escolhido'] = np.where(teste['método'] == teste['poluente'].map(escolha), 'sim', '')
    teste.to_csv(SAIDA / 'B_metricas_teste.csv', index=False)
    for met in ['R²', 'RMSE', 'MAPE (%)']:
        piv = teste.pivot(index='poluente', columns='método', values=met).reindex(POL)
        piv['escolhido'] = [escolha[p] for p in piv.index]
        secao(f'B.3 Teste final, {met}', piv)

    # Série completa: treina com tudo e preenche só as horas vazias
    modelos, perfil = treinar(d)
    completo = d.copy()
    origem = pd.DataFrame('', index=d.index, columns=[c + '_metodo' for c in POL])
    for col in POL:
        falta = d[col].isna()
        completo.loc[falta, col] = prever(d, col, modelos, perfil)[escolha[col]][falta]
        origem.loc[falta, col + '_metodo'] = escolha[col]
    completo.join(origem).to_csv(SAIDA / 'B_poluentes_reconstruidos.csv')

    eqs = '\n'.join(f'- {col}: `correção = {modelos[col]["PG"].modelos[0].expressao()}`' for col in POL)
    secao('B.4 Programas evoluídos (1ª semente; correção somada à interpolação linear)', texto=(
        f'{int(d.isna().sum().sum())} valores preenchidos; faltantes restantes: '
        f'{int(completo.isna().sum().sum())}.\n\n' + eqs))


if __name__ == '__main__':
    t0 = perf_counter()
    desafio_a()
    desafio_b()
    texto = '# Resultados (gerado por desafio_pg.py)\n' + '\n'.join(RELATORIO)
    (SAIDA / 'resultados.md').write_text(texto, encoding='utf-8')
    print(f'\nTempo total: {perf_counter() - t0:.0f}s. Saídas em resultados/')
