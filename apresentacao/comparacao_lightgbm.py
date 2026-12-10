# Compara a solução com um gradient boosting (LightGBM, configuração padrão, sem ajuste fino)
# Mesmas entradas, mesmos cortes e mesmas lacunas artificiais do desafio_pg.py
# Uso: python apresentacao/comparacao_lightgbm.py  (precisa de lightgbm e scikit-learn)
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import desafio_pg as D  # noqa: E402

PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, subsample=0.8,
              subsample_freq=1, colsample_bytree=0.8, verbose=-1)


# Desafio A: mediana de 5 sementes, treino nos 80% iniciais e teste no resto
def desafio_a():
    c = D.carregar_a()
    y = c['mp25']
    corte = int(0.8 * len(c))
    X = D.montar_entradas(c)
    X = X.assign(lag2=y.shift(2), lag3=y.shift(3), dia_sem=c.index.dayofweek)
    ok = y.iloc[:corte].notna()
    obs = y.iloc[corte:]
    tem = obs.notna()
    conjuntos = {'só entradas sem vento': D.SEM_VENTO, 'todas as entradas': D.TODAS,
                 'todas + lags + dia da semana': D.TODAS + ['lag2', 'lag3', 'dia_sem']}
    for nome, cols in conjuntos.items():
        prev = [lgb.LGBMRegressor(random_state=s, **PARAMS)
                .fit(X.iloc[:corte][ok][cols], y.iloc[:corte][ok]).predict(X.iloc[corte:][cols])
                for s in range(5)]
        prev = pd.Series(np.median(prev, axis=0), index=obs.index)
        print('A', nome, D.metricas(obs[tem], prev[tem]))


# Desafio B: LightGBM no lugar da Ridge e da PG como correção da interpolação linear
def rmse_b(treino, aval, seed):
    perfil = treino.groupby(treino.index.hour).mean()
    modelos = {}
    for col in D.POL:
        xs, ys = [], []
        for s in range(10):
            m = D.mascarar(treino, seed=100 + s)
            x = D.entradas(treino.mask(m), col, perfil)[m[col]]
            xs.append(x)
            ys.append(treino[col][m[col]] - x['linear'])
        modelos[col] = lgb.LGBMRegressor(random_state=0, **PARAMS).fit(pd.concat(xs), pd.concat(ys))
    linhas = []
    for r in range(20):
        m = D.mascarar(aval, seed=seed + r)
        vis = aval.mask(m)
        for col in D.POL:
            x = D.entradas(vis, col, perfil)
            est = (x['linear'] + modelos[col].predict(x)).clip(lower=0)
            linhas.append(pd.DataFrame({'pol': col, 'obs': aval[col][m[col]], 'est': est[m[col]]}))
    res = pd.concat(linhas)
    return {c: round(D.metricas(g['obs'], g['est'])['RMSE'], 2) for c, g in res.groupby('pol', sort=False)}


def desafio_b():
    d = D.carregar_b()
    print('B validação', rmse_b(d.iloc[:D.CORTE_VAL], d.iloc[D.CORTE_VAL:D.CORTE_TESTE], seed=1000))
    print('B teste', rmse_b(d.iloc[:D.CORTE_TESTE], d.iloc[D.CORTE_TESTE:], seed=2000))


if __name__ == '__main__':
    desafio_a()
    desafio_b()
