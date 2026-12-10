# Programação genética (regressão simbólica) só com NumPy.
# Programa = árvore em notação prefixa (lista de tokens):
#   str = função, int = coluna de X, float = constante.
# Previsão = a + b * programa(x); a e b saem de mínimos quadrados (escala linear).
# Aptidão = erro normalizado (1 - R²) + penalidade por tamanho (parcimônia).
import numpy as np


# Funções protegidas: nunca geram erro nem infinito
def _div(a, b):
    return np.where(np.abs(b) > 1e-3, np.divide(a, b), 1.0)


def _sqrt(a):
    return np.sqrt(np.abs(a))


def _log(a):
    return np.log1p(np.abs(a))


# nome: (número de argumentos, função, formato do texto)
FUNCOES = {
    'add': (2, np.add, '({} + {})'),
    'sub': (2, np.subtract, '({} - {})'),
    'mul': (2, np.multiply, '({} * {})'),
    'div': (2, _div, '({} / {})'),
    'max': (2, np.maximum, 'max({}, {})'),
    'min': (2, np.minimum, 'min({}, {})'),
    'sqrt': (1, _sqrt, 'sqrt|{}|'),
    'log': (1, _log, 'log(1+|{}|)'),
    'tanh': (1, np.tanh, 'tanh({})'),
}


# Calcula o programa lendo os tokens de trás para frente com uma pilha
def executar(prog, XT):
    pilha = []
    with np.errstate(all='ignore'):
        for tok in reversed(prog):
            if isinstance(tok, str):
                n_args, f, _ = FUNCOES[tok]
                pilha.append(f(*[pilha.pop() for _ in range(n_args)]))
            elif isinstance(tok, int):
                pilha.append(XT[tok])
            else:
                pilha.append(tok)
    return np.broadcast_to(np.asarray(pilha[0], dtype=float), (XT.shape[1],))


# Escreve o programa como equação legível
def texto(prog, nomes):
    pilha = []
    for tok in reversed(prog):
        if isinstance(tok, str):
            n_args, _, fmt = FUNCOES[tok]
            pilha.append(fmt.format(*[pilha.pop() for _ in range(n_args)]))
        elif isinstance(tok, int):
            pilha.append(nomes[tok])
        else:
            pilha.append(f'{tok:.3g}')
    return pilha[0]


# Converte o programa em expressão SymPy (matemática simbólica)
def simbolica(prog, simbolos):
    import sympy as sp
    regras = {
        'add': lambda a, b: a + b,
        'sub': lambda a, b: a - b,
        'mul': lambda a, b: a * b,
        'div': lambda a, b: a / b,
        'max': sp.Max,
        'min': sp.Min,
        'sqrt': lambda a: sp.sqrt(sp.Abs(a)),
        'log': lambda a: sp.log(1 + sp.Abs(a)),
        'tanh': sp.tanh,
    }
    pilha = []
    for tok in reversed(prog):
        if isinstance(tok, str):
            n_args = FUNCOES[tok][0]
            pilha.append(regras[tok](*[pilha.pop() for _ in range(n_args)]))
        elif isinstance(tok, int):
            pilha.append(simbolos[tok])
        else:
            pilha.append(sp.Float(tok, 3))
    return pilha[0]


# Profundidade da árvore
def profundidade(prog):
    pilha = []
    for tok in reversed(prog):
        if isinstance(tok, str):
            n_args = FUNCOES[tok][0]
            pilha.append(1 + max([pilha.pop() for _ in range(n_args)]))
        else:
            pilha.append(1)
    return pilha[0]


# Posição final da subárvore que começa em i
def _fim(prog, i):
    falta = 1
    while falta > 0:
        if isinstance(prog[i], str):
            falta += FUNCOES[prog[i]][0]
        falta -= 1
        i += 1
    return i


class RegressaoSimbolica:
    def __init__(self, populacao=400, geracoes=30, prof_max=6, prof_ini=4, torneio=5,
                 parcimonia=1e-3, p_cruz=0.7, p_mut_sub=0.1, p_hoist=0.05, p_mut_ponto=0.1,
                 p_const=0.2, funcoes=tuple(FUNCOES), elite=2, seed=0, nomes=None):
        self.populacao, self.geracoes = populacao, geracoes
        self.prof_max, self.prof_ini, self.torneio = prof_max, prof_ini, torneio
        self.parcimonia, self.p_const, self.elite = parcimonia, p_const, elite
        self.p_cruz, self.p_mut_sub, self.p_hoist, self.p_mut_ponto = p_cruz, p_mut_sub, p_hoist, p_mut_ponto
        self.funcoes, self.seed, self.nomes = list(funcoes), seed, nomes

    # Preenche faltantes com a mediana do treino e padroniza
    def _matriz(self, X):
        X = np.asarray(X, dtype=float)
        X = np.where(np.isnan(X), self.med, X)
        return np.ascontiguousarray(((X - self.mu) / self.sd).T)

    # Folha aleatória: constante ou coluna
    def _terminal(self):
        if self.rng.random() < self.p_const:
            return float(np.round(self.rng.uniform(-2, 2), 2))
        return int(self.rng.integers(self.n_ent))

    # Árvore aleatória (completo = todos os ramos até a profundidade)
    def _gerar(self, prof, completo):
        if prof <= 1 or (not completo and self.rng.random() < 0.3):
            return [self._terminal()]
        f = self.funcoes[int(self.rng.integers(len(self.funcoes)))]
        prog = [f]
        for _ in range(FUNCOES[f][0]):
            prog += self._gerar(prof - 1, completo)
        return prog

    # Sorteia um nó (90% das vezes uma função)
    def _ponto(self, prog):
        funcs = [i for i, t in enumerate(prog) if isinstance(t, str)]
        if funcs and self.rng.random() < 0.9:
            return funcs[int(self.rng.integers(len(funcs)))]
        folhas = [i for i, t in enumerate(prog) if not isinstance(t, str)]
        return folhas[int(self.rng.integers(len(folhas)))]

    # Cruzamento: troca uma subárvore do alvo por uma do doador
    def _cruzar(self, alvo, doador):
        i = self._ponto(alvo)
        k = self._ponto(doador)
        return alvo[:i] + doador[k:_fim(doador, k)] + alvo[_fim(alvo, i):]

    # Hoist: fica só com um pedaço da árvore (reduz tamanho)
    def _hoist(self, prog):
        i = self._ponto(prog)
        sub = prog[i:_fim(prog, i)]
        k = self._ponto(sub)
        return sub[k:_fim(sub, k)]

    # Mutação de ponto: troca alguns nós por outros do mesmo tipo
    def _mut_ponto(self, prog):
        filho = list(prog)
        for i, tok in enumerate(filho):
            if self.rng.random() >= 0.15:
                continue
            if isinstance(tok, str):
                n_args = FUNCOES[tok][0]
                mesmas = [f for f in self.funcoes if FUNCOES[f][0] == n_args]
                filho[i] = mesmas[int(self.rng.integers(len(mesmas)))]
            elif isinstance(tok, float) and self.rng.random() < 0.5:
                filho[i] = float(np.round(tok + self.rng.normal(0, 0.3), 3))
            else:
                filho[i] = self._terminal()
        return filho

    # Torneio: melhor entre alguns sorteados
    def _escolher(self, aptidao):
        idx = self.rng.integers(len(aptidao), size=self.torneio)
        return idx[np.argmin(aptidao[idx])]

    # Aptidão com escala linear; devolve (aptidão, a, b)
    def _aptidao(self, prog):
        chave = tuple(prog)
        if chave in self._cache:
            return self._cache[chave]
        f = executar(prog, self.XT)
        if not np.all(np.isfinite(f)) or np.abs(f).max() > 1e6:
            r = (np.inf, 0.0, 0.0)
        else:
            fc = f - f.mean()
            vf = fc @ fc
            b = (fc @ self.yc) / vf if vf > 1e-10 * len(f) else 0.0
            res = self.yc - b * fc
            r = ((res @ res) / self.ss + self.parcimonia * len(prog), self.ym - b * f.mean(), b)
        self._cache[chave] = r
        return r

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        self.rng = np.random.default_rng(self.seed)
        self.n_ent = X.shape[1]
        self.nomes = self.nomes or [f'x{j}' for j in range(self.n_ent)]

        # Estatísticas do treino para preencher e padronizar
        med = np.nanmedian(X, axis=0)
        self.med = np.where(np.isnan(med), 0.0, med)
        Xi = np.where(np.isnan(X), self.med, X)
        self.mu, sd = Xi.mean(0), Xi.std(0)
        self.sd = np.where(sd > 0, sd, 1.0)
        self.XT = self._matriz(X)
        self.ym = y.mean()
        self.yc = y - self.ym
        self.ss = max(self.yc @ self.yc, 1e-12)
        self._cache = {}

        # População inicial com profundidades de 2 a prof_ini
        n = self.prof_ini - 1
        pop = [self._gerar(2 + i % n, completo=(i // n) % 2 == 0) for i in range(self.populacao)]

        melhor = (np.inf, None, 0.0, 0.0)
        for g in range(self.geracoes + 1):
            # Avalia e guarda o melhor programa já visto
            avals = [self._aptidao(p) for p in pop]
            apt = np.array([a[0] for a in avals])
            k = int(np.argmin(apt))
            if apt[k] < melhor[0]:
                melhor = (apt[k], pop[k], avals[k][1], avals[k][2])
            if g == self.geracoes:
                break

            # Nova geração: elite + filhos
            nova = [pop[i] for i in np.argsort(apt)[:self.elite]]
            while len(nova) < self.populacao:
                pai = pop[self._escolher(apt)]
                r = self.rng.random()
                if r < self.p_cruz:
                    filho = self._cruzar(pai, pop[self._escolher(apt)])
                elif r < self.p_cruz + self.p_mut_sub:
                    filho = self._cruzar(pai, self._gerar(int(self.rng.integers(2, 5)), False))
                elif r < self.p_cruz + self.p_mut_sub + self.p_hoist:
                    filho = self._hoist(pai)
                elif r < self.p_cruz + self.p_mut_sub + self.p_hoist + self.p_mut_ponto:
                    filho = self._mut_ponto(pai)
                else:
                    filho = list(pai)
                # Filho fundo demais: mantém o pai
                nova.append(filho if profundidade(filho) <= self.prof_max else list(pai))
            pop = nova

        self.aptidao_, self.programa, self.a, self.b = melhor
        # Limita a saída à faixa vista no treino
        f = executar(self.programa, self.XT)
        self.lim = (f.min(), f.max())
        del self.XT, self.yc, self._cache
        return self

    def predict(self, X):
        f = np.clip(executar(self.programa, self._matriz(X)), *self.lim)
        return self.a + self.b * f

    def expressao(self):
        return f'{self.a:.4g} + {self.b:.4g} * {texto(self.programa, self.nomes)}'

    # Equação final a + b * programa, simplificada pelo SymPy
    def expressao_simbolica(self, simbolos):
        import sympy as sp
        f = simbolica(self.programa, simbolos)
        return sp.expand(sp.Float(self.a, 4) + sp.Float(self.b, 4) * f)


# Vários programas com sementes diferentes; previsão = mediana
class ConjuntoPG:
    def __init__(self, n=5, **kw):
        self.n, self.kw = n, kw

    def fit(self, X, y):
        self.modelos = [RegressaoSimbolica(seed=s, **self.kw).fit(X, y) for s in range(self.n)]
        return self

    def predict(self, X):
        return np.median([m.predict(X) for m in self.modelos], axis=0)

    def expressoes(self):
        return [(m.aptidao_, len(m.programa), m.expressao()) for m in self.modelos]
