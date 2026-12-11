# Desafio EV: previsão de MP2,5 (A) e reconstrução de lacunas (B) com regressão simbólica (programação genética)

Trabalho de João Gabriel de Morais Bezerra e Breno Ortiz Nalin, desenvolvido no LSNIA (Laboratório de Simulações Numéricas e Inteligência Artificial). A apresentação de 11 de dezembro de 2026 está em `apresentacao/` (PPTX no tema Fake Beamer e PDF) e é gerada por `python apresentacao/gerar_apresentacao.py`, que usa o SymPy para simplificar as equações evoluídas (requer python-pptx, sympy e matplotlib). A apresentação e a comparação com um LightGBM sem ajuste fino (`python apresentacao/comparacao_lightgbm.py`, que precisa de lightgbm) descrevem a primeira versão da solução, com Ridge e PG, e ainda não refletem as melhorias feitas depois do teste oficial, descritas abaixo.

Este repositório aprimora os notebooks originais (`originais/DesafioA.ipynb` e `originais/DesafioB.ipynb`) com **programação genética (PG)** na forma de regressão simbólica, comparada com Ridge e com modelos de árvores. O código é único e resolve os dois desafios de ponta a ponta: `python desafio_pg.py` carrega os dados de `dados/`, explora as séries e os faltantes, divide cronologicamente em treino, validação e teste, ajusta os modelos só no treino, avalia com R², RMSE e MAPE e grava tudo em `resultados/` (`resultados.md` com as tabelas, `A_previsoes_teste.csv`, `B_metricas_teste.csv`, as versões `_oficial` do teste do organizador, `B_poluentes_reconstruidos.csv` e o log). A execução leva cerca de 3 minutos e depende de NumPy, Pandas e scikit-learn (as florestas e o boosting; a PG é código próprio em NumPy). Cada etapa é uma função própria (`carregar_a`, `validar_a`, `escolher_a`, `testar_a` e as equivalentes do B), o que facilita explicar e reutilizar o código passo a passo. Os notebooks `DesafioA.ipynb` e `DesafioB.ipynb` percorrem essas mesmas etapas, já executados, com tabelas, gráficos e as equações obtidas.

## O motor de programação genética

Em `gp.py`, cada indivíduo é um programa em árvore, guardado em notação prefixa e calculado com uma pilha, em que cada nó é uma operação vetorizada do NumPy. As funções disponíveis são soma, subtração, multiplicação, divisão protegida, `max`, `min`, raiz, logaritmo e `tanh`; `max` e `min` permitem que a evolução descubra limiares e regimes sem que eles sejam escritos à mão. A aptidão usa escala linear: para cada programa f(x), a previsão é a + b·f(x), com a e b obtidos por mínimos quadrados, então a evolução só precisa encontrar a forma da relação. A aptidão final é o erro normalizado (1 - R² no treino) mais uma penalidade por nó, que segura o crescimento das árvores e funciona como regularização. A população inicial mistura árvores completas e parciais; a seleção é por torneio; os operadores são cruzamento de subárvores, mutação de subárvore, mutação de ponto e hoist, com elitismo e limite de profundidade. Programas com saída infinita ou enorme são descartados e a saída do vencedor fica limitada à faixa vista no treino. Como a PG é estocástica, cada modelo reúne programas evoluídos com sementes diferentes (5 no A, 3 no B) e a previsão é a mediana deles.

## Desafio A: MP2,5 de amanhã

A série diária vai de 17/07/2018 a 21/04/2022 (1375 dias, sem buracos no calendário), com MP2,5 medido em 1297 dias e maior lacuna de 15 dias. A meteorologia está completa, exceto o vento, que falta em 7,7% dos dias em blocos de até 55 dias. As entradas são deslocadas um dia, para o modelo ver só o passado: último MP2,5, médias de 3 e 7 dias, variação do último dia, idade da leitura, umidade e sazonalidade; as entradas ricas acrescentam a meteorologia da véspera, o vento em componentes u e v, o dia da semana e o MP2,5 de anteontem. Os 80% iniciais formam o desenvolvimento e os 20% finais, a partir de 21/07/2021, o teste interno (o organizador chama esse trecho de validação).

Os candidatos vão do mais simples ao mais complexo: persistência, Ridge, PG com três conjuntos de entradas, Ridge e PG ajustadas no log do MP2,5, Random Forest, Gradient Boosting e a média Ridge + Random Forest + Gradient Boosting. O log do MP2,5 é o que mais reduz o MAPE, e o vento, que na primeira versão ficava de fora, melhora a previsão quando entra como componentes u e v. A escolha usa 8 janelas cronológicas dentro do desenvolvimento e uma regra de 1 erro padrão pareada: cada modelo é comparado com o melhor nas mesmas janelas, e fica o mais simples cuja diferença de RMSE não passa de 1 erro padrão dessa diferença. A versão pareada é necessária porque as janelas têm dificuldades muito diferentes (o RMSE vai de 4 a 12 entre elas) e esse efeito, comum a todos os modelos, inflava o erro padrão do RMSE de cada um: com a regra anterior, quase todos os modelos ficavam dentro do limite e vencia o mais simples, a Ridge sem vento. Na comparação pareada, os modelos com log e entradas ricas ganham de forma consistente. A média de Ridge, Random Forest e Gradient Boosting teve o menor RMSE médio (6,19) e foi a escolhida, antes de qualquer teste.

| modelo | RMSE val | dif. para o melhor (EP) | R² | RMSE | MAPE (%) | RMSE picos |
|---|---|---|---|---|---|---|
| Persistência | 7,975 | 1,78 (0,41) | 0,279 | 9,122 | 45,3 | 14,5 |
| Ridge (sem vento) | 7,127 | 0,94 (0,21) | 0,429 | 8,118 | 43,7 | 14,6 |
| Ridge (log, ricas) | 6,584 | 0,39 (0,06) | 0,474 | 7,795 | 33,1 | 15,8 |
| PG (sem vento) | 7,118 | 0,93 (0,23) | 0,396 | 8,352 | 43,9 | 15,6 |
| PG (memória 7d) | 6,962 | 0,77 (0,21) | 0,458 | 7,914 | 41,6 | 14,4 |
| Média Ridge + PG (memória 7d) | 6,988 | 0,80 (0,21) | 0,447 | 7,987 | 42,6 | 14,5 |
| PG (todas as entradas) | 6,729 | 0,54 (0,10) | 0,408 | 8,270 | 43,9 | 15,5 |
| PG (log, ricas) | 6,919 | 0,73 (0,13) | 0,393 | 8,369 | 36,5 | 16,9 |
| Random Forest (log, ricas) | 6,332 | 0,14 (0,07) | 0,456 | 7,924 | 33,5 | 16,7 |
| Gradient Boosting (ricas) | 6,367 | 0,17 (0,13) | 0,478 | 7,764 | 35,7 | 15,1 |
| Média Ridge + RF + GB (ricas), escolhida | 6,192 | 0,00 (0,00) | 0,489 | 7,681 | 33,4 | 15,7 |

A tabela traz o RMSE médio na validação (com a diferença pareada para o melhor e seu erro padrão) e as métricas no teste oficial, descrito adiante. A escolhida tem o melhor R² e RMSE do teste oficial, e reduz o MAPE de 43,7% para 33,4% em relação à Ridge sem vento; a Ridge com log e entradas ricas, sozinha, já chega a 33,1%. No teste interno, que inclui o inverno seco de 2021, a escolhida (R² de 0,52 e RMSE de 8,52) fica atrás da Ridge sem vento (0,585 e 7,93): as árvores e o log subestimam ainda mais os picos (viés de -20 µg/m³), então os dois testes não concordam sobre o ganho, e o oficial tem 336 dias contra 247. Nos picos, a persistência continua errando menos que qualquer modelo, a limitação principal que segue em aberto.

As equações da Ridge e da PG, em `resultados/resultados.md`, continuam disponíveis como candidatas interpretáveis. Um dos programas evoluídos é `MP2,5(amanhã) = 18,62 + 2,57·(ultimo_mp25 + media_7d + delta_1d - ur)` (entradas padronizadas): o valor de ontem, a média da semana e a tendência empurram para cima e a umidade para baixo, os mesmos sinais da Ridge. A PG redescobre quase a mesma relação linear, o que mostra que boa parte do sinal é linear; o ganho das árvores vem de interações e não linearidades que a PG com poucas gerações não alcançou.

## Desafio B: reconstrução de lacunas horárias

A série horária vai de 11/06/2024 a 22/08/2024 (1752 horas, sem buracos no calendário). Cada poluente tem cerca de 3% de faltantes em lacunas de até 6 horas, e o NO e o NO₂ somem juntos. Como o valor verdadeiro das lacunas reais é desconhecido, os modelos aprendem e são validados em lacunas artificiais de 2 a 6 horas (5% de cada série, NO e NO₂ juntos), em 30 sorteios no treino e 20 na avaliação. A divisão é cronológica: treino até a hora 1152, validação da hora 1152 à 1392 e teste interno daí em diante.

As entradas de cada hora são a interpolação linear, o perfil horário, a hora do dia, o tempo desde a última e até a próxima medição, os valores medidos logo antes e logo depois da lacuna e os outros poluentes na mesma hora e nas duas horas anteriores e posteriores. Os métodos são o perfil, a interpolação linear, a Ridge, a PG, a média das duas e quatro novos: Random Forest, Extra Trees e as médias Ridge + Extra Trees e Random Forest + Extra Trees. A Ridge e a PG aprendem uma correção somada à interpolação linear; as florestas preveem o valor direto, o que ajuda muito onde a interpolação linear é uma base ruim, como no NO e no NO₂ (o RMSE do NO na validação cai de 12 para 6). Na validação, cada poluente recebe o método simples de menor RMSE, a menos que um complexo ganhe 2% ou mais, e entre os complexos vale o de menor RMSE. Os modelos finais são retreinados com a série inteira e só as 324 horas vazias são preenchidas; `resultados/B_poluentes_reconstruidos.csv` traz, para cada valor preenchido, a coluna `<poluente>_metodo` com o método usado.

| poluente | escolhido na validação | R² | RMSE | MAPE (%) | RMSE da interpolação linear |
|---|---|---|---|---|---|
| O₃ | Média RF + ET | 0,967 | 5,552 | 14,2 | 12,615 |
| NO | Média RF + ET | 0,894 | 4,913 | 66,3 | 12,616 |
| NO₂ | Média Ridge + ET | 0,944 | 5,220 | 24,9 | 14,172 |
| MP2,5 | Média Ridge + ET | 0,806 | 7,756 | 24,8 | 11,902 |
| MP10 | Random Forest | 0,922 | 12,265 | 13,2 | 14,459 |
| CO | Ridge | 0,714 | 148,776 | 26,1 | 286,089 |

A tabela mostra o teste oficial, descrito adiante. Em todos os poluentes o método escolhido reduz bastante o RMSE da interpolação linear. As equações evoluídas pela PG continuam em `resultados/resultados.md` e fazem sentido físico (a correção do O₃ diminui com o NO, que consome O₃, e a do MP2,5 segue o MP10 e o CO), mas as florestas ganharam da PG na maioria dos poluentes. O CO é o mais difícil: a Ridge foi escolhida na validação, mas no teste oficial as árvores teriam errado menos (RMSE perto de 126 contra 149), e a escolha não foi trocada depois de ver o resultado. O MAPE do NO continua inflado pelos zeros; para ele, R² e RMSE são as métricas de referência.

## Teste oficial e comparação com o organizador

O organizador publicou depois os dados de teste (`dados/teste_pm25_diário.csv` e `dados/teste_poluentes_horário.csv`). No A são 344 dias seguintes à série (22/04/2022 a 31/03/2023, 336 com MP2,5 medido), e os modelos são treinados com os 1375 dias do desafio. No B é o valor verdadeiro das 324 horas realmente vazias da série, com os modelos treinados sem esses valores. O `desafio_pg.py` avalia tudo isso nas seções A.6 e B.4 de `resultados/resultados.md` e grava `A_previsoes_teste_oficial.csv` e `B_metricas_teste_oficial.csv`.

O organizador também publicou soluções base, e a comparação abaixo usa as mesmas linhas e as mesmas métricas dele. No A são os 326 dias em que a base dele tem MP2,5 e as entradas completas, e a persistência dá o mesmo resultado nos dois lados (R² de 0,264 e RMSE de 9,201), o que confirma que a comparação é justa. No B as métricas são as dele: R² médio entre os poluentes, RMSE e MAPE (só onde o observado é pelo menos 10) com os poluentes juntos, de modo que o CO, de escala maior, domina o RMSE.

| Desafio A (dia seguinte) | R² | RMSE | MAPE (%) |
|---|---|---|---|
| Persistência | 0,264 | 9,201 | 45,8 |
| Regressão linear do organizador | 0,465 | 7,849 | 35,7 |
| Random Forest do organizador | **0,494** | **7,634** | 37,0 |
| Esta solução | 0,481 | 7,733 | **33,8** |

| Desafio B (geral) | R² | RMSE | MAPE (%) |
|---|---|---|---|
| kNN do organizador | 0,84 | **44,5** | 19,2 |
| Regressão linear do organizador | 0,85 | 60,4 | 20,3 |
| Random Forest do organizador | **0,88** | 53,5 | **16,5** |
| Esta solução | 0,87 | 61,1 | 18,0 |

| RMSE por poluente no B | O₃ | NO | NO₂ | MP2,5 | MP10 | CO |
|---|---|---|---|---|---|---|
| Esta solução | **5,6** | 4,9 | 5,2 | **7,8** | 12,3 | 148,8 |
| Melhor base do organizador | 6,4 | **4,4** | **4,6** | 8,1 | **11,0** | **106,7** |

Em resumo, a solução empata com as bases do organizador: no A fica entre a regressão linear e a Random Forest dele, com o menor MAPE; no B ganha em O₃ e MP2,5, perde um pouco em NO, NO₂ e MP10 e perde mais no CO, que pesa no RMSE geral. A base do organizador para o A também tem uma versão que usa a meteorologia do próprio dia (R² de 0,68), que não é comparável, pois nosso problema é prever o dia seguinte.

## Histórico e limitações

A primeira versão escolhia o modelo do A pelo menor RMSE em 4 janelas, passou a 8 janelas com a regra de 1 erro padrão e usava a Ridge e a PG com entradas sem vento; no B, usava só a Ridge, a PG e a média das duas. Com o teste oficial, essa versão teve no A R² de 0,429 e RMSE de 8,12, e no B ficou atrás das bases do organizador em todos os poluentes. As melhorias descritas acima (log, vento em u e v, regra pareada, florestas, horas vizinhas e mais sorteios de lacunas) foram escolhidas pela validação interna, mas surgiram depois de ver o desempenho da primeira versão no teste oficial e das bases do organizador, e o teste oficial foi lido mais de uma vez durante o desenvolvimento. Os números dele devem ser lidos com essa ressalva: já não são uma medida virgem do desempenho. Ficam em aberto os picos do inverno seco no A, em que todos os modelos subestimam e a persistência erra menos, o CO no B e o MAPE do NO, que os zeros tornam pouco informativo.

## Matemática simbólica

O problema é escrito como uma busca pela função que erra menos. No Desafio A, y_{t+1} = f(x_t) + ε, com x_t formado só pelo passado; no B, ĉ_t = ĉ_t^lin + g(x_t), em que ĉ^lin é a interpolação linear da lacuna e g é uma correção aprendida em lacunas artificiais (as florestas do B preveem o valor direto, sem a interpolação como base). A Ridge tem solução fechada, β = (ZᵀZ + λI)⁻¹Zᵀy, e é usada porque as entradas são correlacionadas (0,817 entre o MP2,5 de hoje e a média de 3 dias). Na PG, a escala linear calcula a e b por mínimos quadrados, e o SymPy converte cada programa evoluído em uma expressão simplificada (`gp.simbolica`), o que mostra, por exemplo, que duas sementes independentes chegaram à mesma equação para o MP2,5 de amanhã.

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
