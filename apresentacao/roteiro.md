# Roteiro da apresentação: Desafio EV com programação genética

João Gabriel de Morais Bezerra e Breno Ortiz Nalin. LSNIA, Laboratório de Simulações Numéricas e Inteligência Artificial. 11 de dezembro de 2026.

A apresentação tem no máximo 10 minutos. A parte principal de `Desafio_EV_PG.pdf` tem 13 slides de conteúdo mais as referências, e o roteiro soma cerca de 9 minutos e 30 segundos, o que deixa uma pequena folga. O João apresenta o problema e a base estatística (slides 1 a 6, cerca de 4 minutos e 20 segundos) e o Breno apresenta os métodos e os resultados (slides 7 a 13, cerca de 5 minutos e 10 segundos). A partir do slide 15 há um apêndice com 15 slides de apoio, que não são apresentados e servem só para as perguntas; o slide 15 lista cada um com o seu número. As falas abaixo são sugestões curtas, com cerca de 130 palavras por minuto; vale ensaiar com cronômetro pelo menos uma vez. Se o tempo apertar, o slide 11 pode ser resumido em uma frase.

## Parte 1: João (slides 1 a 6, cerca de 4 min 20 s)

### Slide 1. Capa (20 s)

Bom dia. Eu sou o João, este é o Breno, e somos do LSNIA. Vamos apresentar a nossa solução para os Desafios A e B: escrevemos os dois problemas em linguagem matemática, resolvemos com regressão Ridge e programação genética e mostramos as equações que os modelos encontraram.

### Slide 2. Os dois desafios (40 s)

O Desafio A é prever o MP2,5 de amanhã usando só o que foi medido até hoje, em 1375 dias de 2018 a 2022, com 5,7% de faltantes e o vento ausente em blocos de até 55 dias. O Desafio B é preencher lacunas de até 6 horas em seis poluentes, em 1752 horas de 2024. O NO tem 271 zeros, o que vai pesar no MAPE.

### Slide 3. Formulação do Desafio A (45 s)

Escrevemos o problema como uma busca por uma função: o MP2,5 de amanhã é f das entradas de hoje mais um ruído. As entradas usam só o passado: o valor de hoje, médias de 3 e 7 dias, a variação de um dia, a umidade e a fase do ano em seno e cosseno. O objetivo é a f que erra menos fora da amostra.

### Slide 4. Formulação do Desafio B (45 s)

No B, o ponto de partida é a interpolação linear da lacuna, e o valor real é essa interpolação mais uma correção g, que depende da hora, do perfil horário e dos outros poluentes. Como não conhecemos o valor real nas lacunas, aprendemos g em lacunas artificiais: escondemos blocos de 2 a 6 horas que conhecemos e medimos o quanto conseguimos recuperar.

### Slide 5. Modelo de regressão múltipla (50 s)

A forma mais simples de f é uma regressão linear múltipla, que escrevemos na notação da aula de MAE0229 do IME USP: y igual a Z beta mais o erro. A segunda matriz já traz os dados reais do treino, que são 1041 dias. Os mínimos quadrados levam às equações normais, Z transposta Z vezes b igual a Z transposta y, e a Ridge, que o Breno vai mostrar, é essa mesma equação com um termo a mais.

### Slide 6. Multicolinearidade (60 s)

O problema dessa regressão é que as entradas andam juntas. O MP2,5 de hoje e a média de 3 dias têm correlação de 0,817, e a variância de cada coeficiente fica multiplicada pelo fator 1 sobre 1 menos r ao quadrado, que aqui dá 3. O VIF dessas duas variáveis fica perto de 4. O sintoma é que a média de 3 dias sai com coeficiente negativo, mesmo tendo correlação positiva com o alvo: as duas dividem a mesma informação. É isso que motiva a Ridge. Passo para o Breno.

## Parte 2: Breno (slides 7 a 13, cerca de 5 min 10 s)

### Slide 7. Ridge (40 s)

A Ridge soma ao erro quadrático uma penalidade lambda sobre o tamanho dos coeficientes. O SymPy calculou o gradiente, e igualando a zero chegamos à solução fechada: as mesmas equações normais com lambda vezes a identidade. Isso encolhe os coeficientes sem zerar, sobretudo nas direções afetadas pela multicolinearidade. O lambda é escolhido por validação deixa um de fora.

### Slide 8. Programação genética (50 s)

Na programação genética, cada indivíduo é uma equação em árvore, com operações como soma, divisão, max, raiz, log e tanh. A cada geração selecionamos por torneio, cruzamos subárvores, mutamos e mantemos os melhores. Pela escala linear, a PG procura só a forma da equação, e os coeficientes a e b saem por mínimos quadrados. A aptidão penaliza equações grandes, e a previsão final é a mediana de cinco sementes.

### Slide 9. Regra de 1 erro padrão (50 s)

Para escolher o modelo, dividimos o treino em 8 janelas cronológicas, sempre treinando só com o passado. A PG com todas as entradas teve o menor RMSE, 6,73, com erro padrão de 0,82, então o limite é 7,55. A Ridge sem vento, com 7,13, está dentro do limite e é mais simples, por isso foi a escolhida. A regra foi fixada antes de olhar o teste.

### Slide 10. Desafio A: resultados (50 s)

No teste, a Ridge teve R² de 0,585 e RMSE de 7,93, contra 0,496 e 8,73 da persistência, que repete o valor de hoje. E a regra se confirmou: a PG com todas as entradas, que venceu a validação, foi a pior entre os modelos treinados, porque sobreajustou à meteorologia. A limitação são os picos do inverno seco de 2021, que os modelos subestimam.

### Slide 11. Equações obtidas (40 s)

Este é o diferencial da PG: as equações. Duas sementes independentes chegaram sozinhas à mesma equação, quase linear, e com os mesmos sinais da Ridge: o passado e a tendência aumentam a previsão, a umidade e o verão diminuem.

### Slide 12. Desafio B: resultados (50 s)

No B, em todos os poluentes o erro cai bastante em relação à interpolação linear; no O₃, o RMSE cai de 19,1 para 11,0, com R² de 0,932. A média da Ridge com a PG foi a melhor em O₃, MP2,5 e MP10, e a Ridge nos outros três. O MAPE alto do NO vem dos zeros, mas o R² de 0,746 mostra que a reconstrução é útil. Ao todo preenchemos 324 horas.

### Slide 13. Conclusões (30 s)

Escrevemos os dois desafios como uma busca por funções com erro mínimo. A Ridge resolve a parte linear com solução fechada e a PG encontra a forma da equação de modo legível. O próximo passo é tratar os picos do inverno seco. O código está no GitHub e as referências estão no slide seguinte. Obrigado.

## Perguntas prováveis e respostas

O número entre parênteses no fim de cada resposta indica o slide que pode ser aberto para apoiar a resposta.

**Por que programação genética e não uma rede neural ou XGBoost?** Temos cerca de mil dias de treino no Desafio A, o que é pouco para modelos com muitos parâmetros, e o objetivo também era entender o fenômeno. A PG devolve uma equação que pode ser lida, simplificada pelo SymPy e comparada com a Ridge; foi assim que vimos que duas sementes chegaram à mesma relação e que as correções do B têm sentido físico. (11 e 30)

**Se a PG com todas as entradas teve o menor erro na validação, por que não foi escolhida?** Porque a diferença estava dentro do ruído da própria validação: o erro padrão entre as janelas era de cerca de 0,8, maior que a vantagem dela. A regra de 1 erro padrão manda escolher o modelo mais simples nesse caso. O teste confirmou: ela caiu de primeira na validação para a pior entre os modelos treinados. (9 e 10)

**Por que não usar validação cruzada comum, com embaralhamento?** Em série temporal, embaralhar coloca dias futuros no treino e dias passados na validação, e o modelo aprende com o futuro. Isso dá um erro otimista. As janelas expansivas sempre treinam só com o passado, como acontece na previsão real. (9)

**Como vocês garantem que não usaram informação do futuro?** No A todas as entradas são deslocadas um dia, então a previsão de amanhã só usa o que existia hoje. A escolha do modelo foi feita antes de olhar o teste. No B o modelo é treinado nas primeiras 1152 horas e avaliado em horas posteriores. (3 e 29)

**Por que o R² do teste do Desafio A não passa de 0,6?** O período de teste inclui o inverno seco de 2021, que é muito diferente do resto da série, e concentra quase todos os picos. Nos dias fora desse período o erro é bem menor. Os picos provavelmente dependem de fatores que não estão nas entradas, como queimadas e inversões térmicas. (28)

**O MAPE de 134% do NO não indica que o modelo é ruim?** Não necessariamente. O NO tem muitos zeros e valores próximos de zero, e qualquer erro pequeno vira um percentual enorme. O R² de 0,746 e o RMSE bem menor que o da interpolação mostram que a reconstrução funciona. (12 e 16)

**Por que a média de 3 dias tem coeficiente negativo?** É efeito da multicolinearidade: ela tem correlação de 0,817 com o MP2,5 de hoje, e os dois coeficientes dividem a mesma informação. O sinal individual deixa de ter interpretação direta; o que importa é o efeito conjunto. (6 e 22)

**Se há multicolinearidade, por que a Ridge escolheu um λ pequeno?** O VIF fica perto de 4, o que é uma multicolinearidade moderada; costuma preocupar acima de 5 ou 10. A validação deixa um de fora escolheu o λ que minimiza o erro de previsão, e com esse nível de correlação um encolhimento pequeno já é suficiente. (25)

**As condições de Gauss-Markov falharam. Isso invalida a regressão?** Não. A heterocedasticidade e as caudas pesadas não tornam os coeficientes viesados; elas afetam os erros padrão e os testes. Por isso não escolhemos o modelo por testes t, e sim pelo erro de previsão em janelas fora da amostra. (23)

**Como vocês sabem que o preenchimento do Desafio B está certo, se o valor real é desconhecido?** Medimos o erro em lacunas artificiais: escondemos valores conhecidos com o mesmo tamanho das lacunas reais, reconstruímos e comparamos. Repetimos isso 20 vezes por período, e os números do teste vêm de horas que o modelo nunca viu. (29)

**A PG é reprodutível?** Sim. As sementes são fixas e a previsão final é a mediana de cinco sementes, o que também reduz a variação entre execuções. Rodar o script de novo gera os mesmos números. (8)

**Como trataram o vento faltante?** O vento falta em blocos longos, de até 55 dias. Os modelos principais não usam vento, e quando alguma entrada falta, a Ridge imputa a mediana do treino. A PG com todas as entradas, que usava o vento, foi justamente a que sobreajustou. (10)

**Por que média simples e não uma combinação ponderada?** Pesos estimados exigiriam mais dados de validação e poderiam sobreajustar. A média simples é robusta e já reduz a variância quando os erros dos dois modelos não são iguais, o que vimos no MP2,5 e no MP10. (27)

**O que vocês fariam com mais tempo?** Modelar os picos diretamente: transformar o alvo com logaritmo, usar regressão por quantis ou incluir variáveis de queimadas e de estabilidade atmosférica. No B, testar lacunas mais longas.

## Definições

**Por que multicolinearidade?** Multicolinearidade é quando duas ou mais explicativas são fortemente correlacionadas entre si, como o MP2,5 de hoje e a média de 3 dias. Ela importa porque o modelo não consegue separar o efeito de cada uma: os coeficientes passam a ter variância alta, podem trocar de sinal e mudam muito com pequenas mudanças nos dados. A previsão em si pode continuar boa, mas a interpretação individual dos coeficientes fica comprometida. A Ridge é a resposta clássica a esse problema.

**Por que Ridge?** A Ridge é uma regressão linear com uma penalidade sobre o tamanho dos coeficientes. Ela aceita um pequeno viés em troca de uma redução grande na variância, o que melhora a previsão quando há multicolinearidade ou poucos dados. Diferente do Lasso, ela encolhe os coeficientes sem zerá-los.

**Mínimos quadrados (MQO).** Método que escolhe os coeficientes que minimizam a soma dos quadrados dos erros. As equações normais são o sistema obtido ao derivar essa soma e igualar a zero.

**Viés e variância.** O viés é o erro sistemático de um modelo simples demais; a variância é a sensibilidade de um modelo complexo demais aos dados de treino. Um bom modelo equilibra os dois.

**Sobreajuste.** Quando o modelo aprende o ruído do treino e perde a capacidade de prever dados novos. Aparece como erro baixo no treino ou na validação e alto no teste, como aconteceu com a PG com todas as entradas.

**R², RMSE e MAPE.** O R² é a fração da variância do alvo explicada pelo modelo; vale 1 no ajuste perfeito e pode ser negativo se o modelo for pior que a média. O RMSE é a raiz do erro quadrático médio, na unidade do poluente. O MAPE é o erro percentual absoluto médio.

**Erro padrão, teste t e teste F.** O erro padrão mede a incerteza de um coeficiente estimado. O teste t divide o coeficiente pelo seu erro padrão para verificar se ele é diferente de zero; valores acima de 2 em módulo costumam indicar significância. O teste F verifica se o conjunto das explicativas explica alguma coisa.

**VIF.** Fator de inflação da variância: quanto a variância de um coeficiente aumenta por causa da correlação com as outras explicativas. É 1 dividido por 1 menos o R² da regressão dessa explicativa contra as demais.

**Condições de Gauss-Markov.** Hipóteses sobre o erro da regressão: média zero, variância constante (homocedasticidade), ausência de correlação entre erros, independência das explicativas e, para os testes, normalidade. Quando valem, o MQO é o melhor estimador linear não viesado.

**Heterocedasticidade.** Quando a variância do erro muda ao longo dos dados. No nosso caso, o erro é muito maior em dias de MP2,5 alto.

**Autocorrelação.** Correlação de uma série com ela mesma deslocada no tempo. Nos resíduos, indicaria que o modelo deixou de aproveitar alguma informação do passado.

**Curtose e caudas pesadas.** O excesso de curtose positivo indica que valores extremos são mais frequentes que numa distribuição normal, o que corresponde aos picos de poluição.

**SVD.** Decomposição em valores singulares, que escreve a matriz de dados como produto de três matrizes. Na Ridge ela mostra quanto cada direção dos dados é encolhida e permite calcular o erro deixa um de fora de forma fechada.

**Validação cruzada deixa um de fora (LOO).** Cada observação é prevista por um modelo treinado sem ela. Na Ridge, há uma fórmula fechada para esse erro, usada para escolher o λ.

**Validação em janelas expansivas.** Divisão cronológica em que o modelo treina com todo o passado até uma data e é avaliado no bloco seguinte, repetindo para vários blocos.

**Regra de 1 erro padrão.** Entre os modelos cujo erro de validação está a até um erro padrão do melhor, escolhe-se o mais simples. Evita trocar simplicidade por uma vantagem que pode ser só ruído.

**Persistência.** Modelo de referência que prevê para amanhã o valor de hoje. Qualquer modelo útil precisa superá-lo.

**Programação genética e regressão simbólica.** A programação genética evolui programas, aqui equações em forma de árvore, imitando a seleção natural. Quando o objetivo é encontrar uma equação que explique os dados, chama-se regressão simbólica.

**Seleção por torneio, cruzamento, mutação e elitismo.** No torneio, sorteiam-se alguns indivíduos e o melhor vira pai. O cruzamento troca subárvores entre dois pais. A mutação altera parte de uma árvore. O elitismo copia os melhores indivíduos para a geração seguinte sem alteração.

**Escala linear.** Técnica de Keijzer em que a PG avalia a forma da equação e os coeficientes a e b são calculados por mínimos quadrados. A PG não precisa acertar escala e deslocamento, o que acelera muito a busca.

**Parcimônia e inchaço (bloat).** Sem controle, as árvores da PG tendem a crescer sem melhorar o erro. A penalidade de parcimônia soma ao erro um termo proporcional ao tamanho da árvore.

**PG multigene (MGGP).** Variante em que cada indivíduo tem vários termos evoluídos, combinados por uma regressão linear. Inspirou a nossa combinação de Ridge com PG.

**Interpolação linear.** Preenche uma lacuna com a reta entre o último valor antes e o primeiro depois dela. É o ponto de partida do Desafio B.

**Lacunas artificiais.** Valores conhecidos escondidos de propósito para medir o erro de reconstrução, já que o valor real nas lacunas verdadeiras é desconhecido.

**Matemática simbólica (SymPy).** Manipulação de expressões matemáticas como símbolos, e não como números. Usamos o SymPy para derivar o custo da Ridge, resolver as equações da escala linear e simplificar as equações evoluídas pela PG.
