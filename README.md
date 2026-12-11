# Desafio EV: previsão de MP2,5 (A) e reconstrução de lacunas (B) com regressão simbólica (programação genética)

Trabalho de João Gabriel de Morais Bezerra e Breno Ortiz Nalin, desenvolvido no LSNIA (Laboratório de Simulações Numéricas e Inteligência Artificial). A apresentação de 11 de dezembro de 2026 está em `apresentacao/` (PPTX no tema Fake Beamer e PDF) e é gerada por `python apresentacao/gerar_apresentacao.py`, que usa o SymPy para simplificar as equações evoluídas (requer python-pptx, sympy e matplotlib; o pipeline principal continua só com NumPy e Pandas). A solução também foi comparada com um LightGBM sem ajuste fino (números gerados por `python apresentacao/comparacao_lightgbm.py`, que precisa de lightgbm e scikit-learn): no Desafio A a Ridge vence em R² e RMSE; no B o LightGBM seria melhor em O₃, NO e NO₂ e pior em MP2,5 e CO.

Este repositório aprimora os notebooks originais (`originais/DesafioA.ipynb` e `originais/DesafioB.ipynb`) com **programação genética (PG)** na forma de regressão simbólica. O código é único e resolve os dois desafios de ponta a ponta: `python desafio_pg.py` carrega os dados de `dados/`, explora as séries e os faltantes, divide cronologicamente em treino, validação e teste, ajusta os modelos só no treino, avalia com R², RMSE e MAPE e grava tudo em `resultados/` (`resultados.md` com as tabelas, `A_previsoes_teste.csv`, `B_metricas_teste.csv`, as versões `_oficial` do teste do organizador, `B_poluentes_reconstruidos.csv` e o log). A execução leva cerca de 2 minutos e depende só de NumPy e Pandas. Cada etapa é uma função própria (`carregar_a`, `validar_a`, `escolher_a`, `testar_a` e as equivalentes do B), o que facilita explicar e reutilizar o código passo a passo. Os notebooks `DesafioA.ipynb` e `DesafioB.ipynb` percorrem essas mesmas etapas, já executados, com tabelas, gráficos e as equações obtidas.

## O motor de programação genética

Em `gp.py`, cada indivíduo é um programa em árvore, guardado em notação prefixa e calculado com uma pilha, em que cada nó é uma operação vetorizada do NumPy. As funções disponíveis são soma, subtração, multiplicação, divisão protegida, `max`, `min`, raiz, logaritmo e `tanh`; `max` e `min` permitem que a evolução descubra limiares e regimes sem que eles sejam escritos à mão. A aptidão usa escala linear: para cada programa f(x), a previsão é a + b·f(x), com a e b obtidos por mínimos quadrados, então a evolução só precisa encontrar a forma da relação. A aptidão final é o erro normalizado (1 - R² no treino) mais uma penalidade por nó, que segura o crescimento das árvores e funciona como regularização. A população inicial mistura árvores completas e parciais; a seleção é por torneio; os operadores são cruzamento de subárvores, mutação de subárvore, mutação de ponto e hoist, com elitismo e limite de profundidade. Programas com saída infinita ou enorme são descartados e a saída do vencedor fica limitada à faixa vista no treino. Como a PG é estocástica, cada modelo reúne programas evoluídos com sementes diferentes (5 no A, 3 no B) e a previsão é a mediana deles.

## Desafio A: MP2,5 de amanhã

A série diária vai de 17/07/2018 a 21/04/2022 (1375 dias, sem buracos no calendário), com MP2,5 medido em 1297 dias e maior lacuna de 15 dias. A meteorologia está completa, exceto o vento, que falta em 7,7% dos dias em blocos de até 55 dias. As entradas são deslocadas um dia, para o modelo ver só o passado: último MP2,5, médias de 3 e 7 dias, variação do último dia, idade da leitura, umidade, sazonalidade e, na versão completa, a meteorologia da véspera. Os 80% iniciais formam o desenvolvimento e os 20% finais, a partir de 21/07/2021, o teste interno (o organizador chama esse trecho de validação).

A escolha do modelo usa 8 janelas cronológicas dentro do desenvolvimento e a regra de 1 erro padrão: entre os modelos cujo RMSE médio fica até o melhor mais um erro padrão, fica o mais simples. A regra existe porque as diferenças entre os modelos são pequenas perto da variação entre janelas: a PG com todas as entradas teve o menor RMSE médio (6,73), mas com erro padrão de 0,82, e todos os modelos exceto a persistência ficam abaixo do limite de 7,55. Pela regra, a escolhida antes do teste foi a **Ridge sem vento**, o modelo mais simples desse grupo.

| modelo | RMSE val | EP val | R² teste | RMSE teste | MAPE teste (%) | RMSE picos teste |
|---|---|---|---|---|---|---|
| Persistência | 7,975 | 1,145 | 0,496 | 8,734 | 43,2 | 15,5 |
| Ridge (sem vento), escolhida | 7,127 | 0,911 | **0,585** | **7,925** | 40,9 | 18,5 |
| PG (sem vento) | 7,118 | 0,949 | 0,557 | 8,186 | 42,2 | 20,1 |
| PG (memória 7d) | 6,962 | 0,927 | 0,569 | 8,072 | 41,2 | 19,8 |
| Média Ridge + PG (memória 7d) | 6,988 | 0,923 | 0,580 | 7,967 | 40,8 | 19,1 |
| PG (todas as entradas) | **6,729** | 0,819 | 0,533 | 8,399 | **39,9** | 21,4 |

O teste confirma a escolha: a Ridge teve o melhor R² e RMSE, com a média Ridge + PG praticamente empatada. A PG com todas as entradas, que venceu a validação, caiu no teste: ela usa muitas variáveis meteorológicas e as relações aprendidas no desenvolvimento não se repetiram no período final, um sobreajuste que a regra de 1 erro padrão evitou. Corrigindo a versão anterior deste relatório, a queda **não** se explica pela falta de vento. Nos 42 dias de teste sem vento, todos os modelos erram de forma parecida (RMSE perto de 15), inclusive os que nem usam vento, e a PG com todas as entradas perde justamente nos dias normais (RMSE 5,99 contra 5,67 da PG com memória). Esses 42 dias, de 21/07 a 02/09/2021, são o inverno seco: a média de MP2,5 foi 29,5 µg/m³ contra 15,1 no resto do teste, e ali estão 15 dos 19 dias de pico. Ridge e PG subestimam os picos (viés de -15 a -18 µg/m³) e a persistência erra menos neles (RMSE 15,5), a limitação principal que continua em aberto.

As equações ajudam a explicar o resultado. Um dos programas evoluídos é `MP2,5(amanhã) = 18,62 + 2,57·(ultimo_mp25 + media_7d + delta_1d - ur)` (entradas padronizadas): o valor de ontem, a média da semana e a tendência empurram para cima e a umidade para baixo, os mesmos sinais da Ridge (`+6,21·ultimo_mp25`, `-2,04·ur`, `-2,17·cos_ano`). A PG redescobriu quase a mesma relação linear, por isso empata com a Ridge; o ganho dela aparece quando há não linearidade real, como no Desafio B. Todas as equações estão em `resultados/resultados.md`.

## Desafio B: reconstrução de lacunas horárias

A série horária vai de 11/06/2024 a 22/08/2024 (1752 horas, sem buracos no calendário). Cada poluente tem cerca de 3% de faltantes em lacunas de até 6 horas, e o NO tem 271 zeros, o que torna o MAPE dele pouco confiável. Como o valor real nas lacunas é desconhecido, escondemos blocos de 2 a 6 horas de valores conhecidos (cerca de 5% de cada série; NO e NO₂ somem juntos por virem do mesmo sensor) e medimos o erro só nessas horas, com 20 sorteios por período. O treino vai até a hora 1152, a validação da hora 1152 à 1392 e o teste da hora 1392 ao fim. Ridge e PG aprendem a correção da interpolação linear a partir do perfil horário, da hora do dia, dos outros poluentes na mesma hora e da posição dentro da lacuna (horas desde a última e até a próxima medição). A novidade desta versão é um terceiro método, a média das correções da Ridge e da PG, que combina dois modelos com erros diferentes. Um método complexo só é escolhido se reduzir o RMSE de validação em pelo menos 2% em relação ao melhor método simples (perfil ou interpolação linear).

| poluente | escolhido na validação | R² teste | RMSE teste | MAPE teste (%) | RMSE linear |
|---|---|---|---|---|---|
| O₃ | Média Ridge + PG | 0,932 | 11,040 | 35,2 | 19,122 |
| NO | Ridge | 0,746 | 10,696 | 134,1 | 20,203 |
| NO₂ | Ridge | 0,830 | 9,823 | 26,4 | 16,919 |
| MP2,5 | Média Ridge + PG | 0,814 | 8,403 | 28,1 | 10,098 |
| MP10 | Média Ridge + PG | 0,843 | 32,144 | 23,8 | 37,586 |
| CO | Ridge | 0,831 | 158,974 | 31,7 | 342,174 |

Em todos os poluentes o método escolhido reduz bastante o erro da interpolação linear; no O₃, o RMSE cai de 19,1 para 11,0. Em relação à versão anterior, que escolhia a PG pura para O₃, MP2,5 e MP10, a média melhorou o teste no MP2,5 (RMSE de 8,61 para 8,40) e no MP10 (de 33,25 para 32,14) e piorou um pouco no O₃ (de 10,69 para 11,04). As equações evoluídas fazem sentido físico: a correção do O₃ diminui com o NO (o NO consome O₃) e a do MP2,5 segue o MP10 e o CO, que vêm das mesmas fontes. Por fim, os modelos são retreinados com a série inteira e só as 324 horas vazias são preenchidas; `resultados/B_poluentes_reconstruidos.csv` traz, para cada valor preenchido, a coluna `<poluente>_metodo` com o método usado.

## Teste oficial do organizador

O organizador publicou depois os dados de teste (`dados/teste_pm25_diário.csv` e `dados/teste_poluentes_horário.csv`). Eles não foram usados em nenhuma escolha: os modelos escolhidos na validação continuam os mesmos, e o `desafio_pg.py` apenas os avalia nesses dados (seções A.6 e B.4 de `resultados/resultados.md`, mais `A_previsoes_teste_oficial.csv` e `B_metricas_teste_oficial.csv`). Como a revisão do método foi feita depois de ver o teste interno, o teste oficial é a medida mais limpa do desempenho. O teste interno é o último trecho da própria série (21/07/2021 a 21/04/2022 no A e as horas 1392 em diante no B); o organizador chama o trecho do A de validação.

No Desafio A, o teste oficial tem 344 dias (22/04/2022 a 31/03/2023, 336 com MP2,5 medido), e os modelos são treinados com os 1375 dias do desafio. A Ridge sem vento, escolhida antes, supera a persistência, e a PG com memória de 7 dias fica um pouco à frente (R² de 0,458), uma diferença pequena que a regra de 1 erro padrão já tratava como empate. O R² é menor que no teste interno, como se espera com dados realmente novos, e nos picos a persistência erra tanto quanto os demais.

| modelo | R² | RMSE | MAPE (%) | RMSE picos |
|---|---|---|---|---|
| Persistência | 0,279 | 9,122 | 45,3 | 14,5 |
| Ridge (sem vento), escolhida | 0,429 | 8,118 | 43,7 | 14,6 |
| PG (sem vento) | 0,396 | 8,352 | 43,9 | 15,5 |
| PG (memória 7d) | 0,458 | 7,914 | 41,6 | 14,4 |
| Média Ridge + PG (memória 7d) | 0,447 | 7,987 | 42,6 | 14,5 |
| PG (todas as entradas) | 0,408 | 8,270 | 43,9 | 15,5 |

No Desafio B, o teste oficial é o valor verdadeiro das 324 horas realmente vazias da série, e os modelos são treinados com a série inteira, sem esses valores. O método escolhido reduz o RMSE da interpolação linear em todos os poluentes, menos no MP10, onde ele empata (14,6 contra 14,5); no MP10 a Ridge sozinha teria sido um pouco melhor (13,9). O CO é o mais difícil (R² de 0,65), e o MAPE do NO continua inflado pelos zeros.

| poluente | escolhido na validação | R² | RMSE | MAPE (%) | RMSE linear |
|---|---|---|---|---|---|
| O₃ | Média Ridge + PG | 0,905 | 9,405 | 22,9 | 12,615 |
| NO | Ridge | 0,745 | 7,638 | 125,5 | 12,616 |
| NO₂ | Ridge | 0,878 | 7,708 | 35,5 | 14,172 |
| MP2,5 | Média Ridge + PG | 0,706 | 9,540 | 29,6 | 11,902 |
| MP10 | Média Ridge + PG | 0,889 | 14,606 | 11,4 | 14,459 |
| CO | Ridge | 0,651 | 164,158 | 31,3 | 286,089 |

## Histórico e limitações

A versão anterior escolhia o modelo do A pelo menor RMSE em 4 janelas, o que levou à PG com todas as entradas e a um teste pior. Esta revisão passou para 8 janelas com a regra de 1 erro padrão e trocou o híbrido Ridge + PG no resíduo (RMSE de teste 7,89, empatado com a Ridge na validação) pela média simples, mais fácil de explicar. Como essas mudanças foram feitas depois de ver o primeiro teste, os números de teste desta versão devem ser lidos com essa ressalva. Ficam em aberto os picos do inverno seco no A, em que Ridge e PG subestimam, e o MAPE do NO, que os zeros tornam pouco informativo; para ele, R² e RMSE são as métricas de referência.

## Matemática simbólica

O problema é escrito como uma busca pela função que erra menos. No Desafio A, y_{t+1} = f(x_t) + ε, com x_t formado só pelo passado; no B, ĉ_t = ĉ_t^lin + g(x_t), em que ĉ^lin é a interpolação linear da lacuna e g é uma correção aprendida em lacunas artificiais. A Ridge tem solução fechada, β = (ZᵀZ + λI)⁻¹Zᵀy, e é usada porque as entradas são correlacionadas (0,817 entre o MP2,5 de hoje e a média de 3 dias). Na PG, a escala linear calcula a e b por mínimos quadrados, e o SymPy converte cada programa evoluído em uma expressão simplificada (`gp.simbolica`), o que mostra, por exemplo, que duas sementes independentes chegaram à mesma equação para o MP2,5 de amanhã.

## Referências

1. IBM. O que é regressão ridge? 2023. https://www.ibm.com/br-pt/think/topics/ridge-regression
2. Soczi, M. Ridge regression: step by step introduction with example. Medium. https://medium.com/@msoczi/ridge-regression-step-by-step-introduction-with-example-0d22dddb7d54
3. DataCamp. Tutorial de regressão Lasso e Ridge em Python. 2024. https://www.datacamp.com/pt/tutorial/tutorial-lasso-ridge-regression
4. Turing Talks #20: Regressão de Ridge e Lasso. Medium. https://medium.com/turing-talks/turing-talks-20-regress%C3%A3o-de-ridge-e-lasso-a0fc467b5629
5. IME USP, MAE0229. Aula 4: Regressão linear múltipla. https://users.ime.usp.br/~yambar/MAE0229/Aula%204%20Regressao%20Linear%20Multipla/Aula%204.pdf
6. Hoerl, A. E.; Kennard, R. W. Ridge regression: biased estimation for nonorthogonal problems. Technometrics, 12(1), 1970.
7. Koza, J. R. Genetic Programming: on the programming of computers by means of natural selection. MIT Press, 1992.
8. Keijzer, M. Improving symbolic regression with interval arithmetic and linear scaling. EuroGP 2003, LNCS 2610.
9. Searson, D. P.; Leahy, D. E.; Willis, M. J. GPTIPS: an open source genetic programming toolbox for multigene symbolic regression. IMECS 2010.
10. La Cava, W. et al. Learning concise representations for regression by evolving networks of trees (FEAT). ICLR 2019.
11. Hastie, T.; Tibshirani, R.; Friedman, J. The Elements of Statistical Learning. 2ª ed., Springer, 2009.
