# Roteiro da apresentação: Desafio EV com programação genética

João Gabriel de Morais Bezerra e Breno Ortiz Nalin. LSNIA, Laboratório de Simulações Numéricas e Inteligência Artificial. 11 de dezembro de 2026.

O roteiro acompanha os 29 slides de `Desafio_EV_PG.pdf` e foi pensado para cerca de 25 minutos de fala, mais as perguntas. A divisão segue a lógica da apresentação: o João apresenta o problema e a base estatística (slides 1 a 15), e o Breno apresenta os métodos, a escolha do modelo e os resultados (slides 16 a 29). Os tempos são indicativos; se faltar tempo, os slides 12, 14 e 24 podem ser resumidos em uma frase cada. As falas abaixo são sugestões para guiar a explicação, não um texto para ler.

## Parte 1: João (slides 1 a 15, cerca de 12 minutos)

### Slide 1. Capa (30 s)

Bom dia. Eu sou o João, este é o Breno, e somos do LSNIA, o Laboratório de Simulações Numéricas e Inteligência Artificial. Vamos apresentar a nossa solução para os Desafios A e B, que tratam de previsão e reconstrução de séries de poluentes. A ideia central do trabalho foi escrever os dois problemas em linguagem matemática, resolver com uma regressão Ridge e com programação genética, e mostrar as equações que os modelos encontraram. Eu começo pelo problema e pela parte estatística, e o Breno segue com os métodos e os resultados.

### Slide 2. Os dois desafios (1 min)

O Desafio A é prever o MP2,5 de amanhã usando só o que já foi medido até hoje. São 1375 dias, de 2018 a 2022, com 5,7% dos dias sem MP2,5 e com o vento faltando em blocos de até 55 dias. O Desafio B é preencher lacunas horárias de seis poluentes entre junho e agosto de 2024: são 1752 horas, cerca de 3% faltantes, em lacunas de até 6 horas. Vale já destacar que o NO tem 271 zeros, o que vai pesar no MAPE mais adiante.

### Slide 3. Formulação do Desafio A (1 min)

Escrevemos o problema como uma busca por uma função. O MP2,5 de amanhã é uma função f do vetor de entradas de hoje mais um ruído. As entradas usam só o passado: o valor de hoje, médias de 3 e 7 dias, a variação de um dia, a umidade e a fase do ano em seno e cosseno, para que dezembro fique perto de janeiro. O objetivo é a função que minimiza o erro quadrático fora da amostra. Tudo o que vem depois é uma forma diferente de procurar essa f.

### Slide 4. Formulação do Desafio B (1 min)

No B o ponto de partida é a interpolação linear entre a última medição antes da lacuna e a primeira depois. O valor real é essa interpolação mais uma correção g que depende do contexto: hora do dia, perfil horário típico, outros poluentes e a posição dentro da lacuna. O problema é que não conhecemos o valor real dentro das lacunas. Por isso aprendemos g em lacunas artificiais, ou seja, escondemos valores que conhecemos e medimos o quanto conseguimos recuperar.

### Slide 5. Métricas (40 s)

Usamos as três métricas pedidas. O R² mede a fração da variância explicada; o RMSE mede o erro típico na unidade do poluente e pune mais os erros grandes; o MAPE mede o erro percentual. O MAPE ignora valores nulos e explode quando o valor real é próximo de zero, e é por isso que o NO terá MAPE alto mesmo com um bom R².

### Slide 6. Como resolvemos (40 s)

Seguimos as etapas pedidas: carregar, explorar faltantes, dividir no tempo sem embaralhar, ajustar só no treino, escolher na validação com uma regra definida antes de olhar o teste, e avaliar no teste. Tudo roda em um único script, `python desafio_pg.py`, em cerca de dois minutos.

### Slides 7 e 8. Dados como vetores (1 min)

Aqui começamos a usar a notação da aula de regressão múltipla do IME USP. Cada dia é uma observação: um vetor com o alvo, que é o MP2,5 de amanhã, e as seis explicativas. No Desafio B, cada hora escondida é uma observação, e o alvo é a diferença entre o valor real e a interpolação linear.

### Slide 9. Modelo de regressão múltipla (1 min)

O modelo linear com seis explicativas é a forma mais simples de f. Em forma matricial, y é igual a Z vezes beta mais o erro. A segunda matriz mostra os dados reais do treino: a primeira linha é 18 de julho de 2018, com MP2,5 de 49,92 hoje e 60,00 no dia seguinte. São 1041 dias completos no treino.

### Slide 10. Equações normais (1 min)

Mínimos quadrados minimiza a soma dos quadrados dos erros. Derivando em relação a cada coeficiente e igualando a zero, temos sete equações lineares em sete incógnitas, que em forma matricial ficam Z transposta Z vezes b igual a Z transposta y. Esse resultado é importante porque a Ridge, que o Breno vai mostrar, é exatamente essa equação com um termo lambda somado na diagonal.

### Slide 11. Duas explicativas: MP2,5 e umidade (1 min 30 s)

Com só duas explicativas dá para usar as fórmulas de covariância e variância da aula. O resultado é que cada micrograma a mais hoje, com a umidade fixa, soma 0,56 amanhã, e cada ponto de umidade, com o MP2,5 fixo, tira 0,17. O ponto interessante é que, sem a umidade, o coeficiente do MP2,5 de hoje sobe para 0,66. Isso acontece porque dias secos acumulam poluição: a correlação entre MP2,5 e umidade é de menos 0,65, e parte do efeito aparente do MP2,5 de hoje na verdade imita a umidade. É o efeito imitador da aula.

### Slide 12. Coeficientes com 6 explicativas (1 min)

Com as entradas padronizadas, os coeficientes ficam comparáveis. O MP2,5 de hoje pesa mais, com t de 14,2; umidade e fase do ano também são significativas; a idade da leitura não é, com t de menos 0,4. O R² no treino é 0,489 e o F é 164,7, então o modelo como um todo é claramente significativo.

### Slide 13. Multicolinearidade (1 min 30 s)

A variância de um coeficiente cresce com o fator 1 sobre 1 menos r ao quadrado. O MP2,5 de hoje e a média de 3 dias têm correlação de 0,817, e o VIF dessas duas variáveis fica perto de 4. Isso explica um resultado que parece estranho: a média de 3 dias sai com coeficiente negativo, mesmo tendo correlação positiva com o alvo. As duas variáveis dividem a mesma informação, e os coeficientes ficam instáveis. Essa é a motivação para a Ridge.

### Slide 14. Gauss-Markov (1 min)

Conferimos as condições nos resíduos. A média zero é garantida pelo intercepto e a autocorrelação é baixa, 0,05. Mas duas condições falham: a variância dos resíduos cresce de 4,5 para 12,1 do primeiro ao quarto quartil do MP2,5, e as caudas são pesadas. Na prática, os picos quebram as hipóteses, e os erros padrão da teoria ficam otimistas. Por isso a escolha final do modelo não foi feita por testes t, e sim por validação no tempo.

### Slide 15. Desafio B como regressão (40 s)

No B a parte linear da correção é também uma regressão múltipla, agora sobre as horas escondidas. Os outros poluentes da mesma hora são explicativas fortes, porque NO e NO₂ vêm do mesmo sensor e MP2,5 e MP10 vêm das mesmas fontes. Com isso eu passo para o Breno, que vai mostrar como a Ridge e a programação genética resolvem essas regressões.

## Parte 2: Breno (slides 16 a 29, cerca de 13 minutos)

### Slide 16. Ridge: do custo à solução (1 min)

A Ridge soma ao erro quadrático uma penalidade lambda vezes a norma do vetor de coeficientes. O gradiente foi calculado pelo SymPy, e igualando a zero chegamos à solução fechada: o mesmo sistema das equações normais com lambda vezes a identidade somado a Z transposta Z. Com lambda igual a zero voltamos aos mínimos quadrados.

### Slide 17. Encolhimento e escolha de λ (1 min 30 s)

Usando a decomposição em valores singulares, cada direção vira um problema de uma variável, e o SymPy mostra que o peso da Ridge é o de mínimos quadrados multiplicado por s ao quadrado sobre s ao quadrado mais lambda. Esse fator está entre zero e um: o peso encolhe sem zerar, e encolhe mais nas direções fracas, que são justamente as causadas pela multicolinearidade. O lambda é escolhido entre 0,01 e 100 pela validação deixa um de fora, que tem fórmula fechada e não exige reajustar o modelo n vezes.

### Slide 18. Não linear via regressão linear (1 min)

Na aula, uma transformação escolhida à mão torna o modelo linear nos parâmetros. A programação genética faz a mesma coisa, só que a transformação z igual a f de x não é escolhida, ela é evoluída. Depois que a PG encontra f, os coeficientes a e b saem por mínimos quadrados. No exemplo real, a PG encontrou um max que cria dois regimes: quando o MP2,5 está subindo ou no inverno, a previsão sobe mais.

### Slide 19. Programação genética (1 min 30 s)

Cada indivíduo é uma equação em forma de árvore, montada com operações como soma, divisão protegida, max, min, raiz, log e tanh, além das variáveis e constantes. A cada geração escolhemos pais por torneio, trocamos subárvores no cruzamento, aplicamos mutações e mantemos os melhores. A escala linear de Keijzer faz a PG procurar só a forma da equação, porque a e b saem das equações normais. A aptidão é o erro normalizado mais uma penalidade pelo tamanho, para evitar equações enormes. No A usamos 500 indivíduos por 40 gerações, e a previsão final é a mediana de cinco sementes.

### Slide 20. Ridge + PG (1 min)

A Ridge resolve bem a parte linear e a PG busca a parte não linear. Como os erros dos dois modelos são diferentes, a média das previsões reduz a variância. É o mesmo princípio da PG multigene, em que uma regressão linear combina os termos evoluídos.

### Slide 21. Regra de 1 erro padrão (1 min 30 s)

Os 80% iniciais do Desafio A foram divididos em 8 janelas cronológicas, e cada modelo foi treinado só com o passado de cada janela. Tiramos a média e o erro padrão do RMSE. A regra é ficar com o modelo mais simples cujo erro esteja dentro de um erro padrão do melhor. A PG com todas as entradas teve o menor RMSE, 6,729, com erro padrão de 0,819, então o limite é 7,548. A Ridge sem vento, com 7,127, está dentro do limite e é mais simples, então foi escolhida. Essa regra foi fixada antes de olhar o teste.

### Slide 22. Desafio A: resultados (1 min 30 s)

No teste a Ridge teve R² de 0,585, RMSE de 7,93 e MAPE de 40,9%, contra 0,496, 8,73 e 43,2% da persistência, que é repetir o valor de hoje. E a regra se mostrou certa: a PG com todas as entradas, que venceu na validação, foi a pior no teste entre os modelos treinados, com R² de 0,533. Ela tinha se ajustado demais à meteorologia do período de treino.

### Slide 23. O que os resultados mostram (1 min)

Todos os modelos batem a persistência. A limitação está nos picos: o teste pega o inverno seco de 2021, de 21 de julho a 2 de setembro, com MP2,5 médio de 29,5 contra 15,1 no resto, e esse período concentra 15 dos 19 dias de pico do teste. Os modelos subestimam esses picos em 15 a 18 microgramas por metro cúbico.

### Slide 24. Equações obtidas (1 min)

Aqui está o diferencial da PG: as equações. Duas sementes independentes chegaram sozinhas à mesma equação, quase linear, e com os mesmos sinais da Ridge: o passado e a tendência aumentam a previsão, a umidade e o verão diminuem.

### Slide 25. Lacunas artificiais (1 min)

No B escondemos blocos de 2 a 6 horas, cerca de 5% de cada série, com NO e NO₂ sumindo juntos porque vêm do mesmo sensor, e repetimos 20 sorteios. O treino vai até a hora 1152, a validação até a 1392 e o teste até o fim. Um método complexo só é escolhido se reduzir o RMSE de validação em pelo menos 2%.

### Slide 26. Desafio B: resultados (1 min)

Em todos os poluentes o erro cai bastante em relação à interpolação linear. No O₃ o RMSE cai de 19,1 para 11,0, com R² de 0,932. A média Ridge mais PG foi escolhida para O₃, MP2,5 e MP10, e a Ridge para NO, NO₂ e CO. O MAPE de 134% do NO vem dos zeros e dos valores muito baixos: o R² de 0,746 mostra que a reconstrução é útil. No fim, 324 horas foram preenchidas.

### Slide 27. Correções da PG (40 s)

As correções evoluídas fazem sentido físico: a do O₃ diminui com o NO, que consome ozônio, e a do MP2,5 acompanha o MP10 e o CO, que vêm das mesmas fontes.

### Slides 28 e 29. Conclusões e referências (1 min)

Escrevemos os dois desafios como uma busca por f e g com erro mínimo. A Ridge tem solução fechada e controla a multicolinearidade; a PG busca a forma da equação e devolve modelos legíveis. No A a Ridge venceu e a PG redescobriu a mesma relação; no B a média das duas foi a melhor em três poluentes. O próximo passo é tratar os picos do inverno seco. As referências estão no último slide e o código está no GitHub. Obrigado, ficamos à disposição para perguntas.

## Perguntas prováveis e respostas

**Por que programação genética e não uma rede neural ou XGBoost?** Temos cerca de mil dias de treino no Desafio A, o que é pouco para modelos com muitos parâmetros, e o objetivo também era entender o fenômeno. A PG devolve uma equação que pode ser lida, simplificada pelo SymPy e comparada com a Ridge; foi assim que vimos que duas sementes chegaram à mesma relação e que as correções do B têm sentido físico.

**Se a PG com todas as entradas teve o menor erro na validação, por que não foi escolhida?** Porque a diferença estava dentro do ruído da própria validação: o erro padrão entre as janelas era de cerca de 0,8, maior que a vantagem dela. A regra de 1 erro padrão manda escolher o modelo mais simples nesse caso. O teste confirmou: ela caiu de primeira na validação para a pior entre os modelos treinados.

**Por que não usar validação cruzada comum, com embaralhamento?** Em série temporal, embaralhar coloca dias futuros no treino e dias passados na validação, e o modelo aprende com o futuro. Isso dá um erro otimista. As janelas expansivas sempre treinam só com o passado, como acontece na previsão real.

**Como vocês garantem que não usaram informação do futuro?** No A todas as entradas são deslocadas um dia, então a previsão de amanhã só usa o que existia hoje. A escolha do modelo foi feita antes de olhar o teste. No B o modelo é treinado nas primeiras 1152 horas e avaliado em horas posteriores.

**Por que o R² do teste do Desafio A não passa de 0,6?** O período de teste inclui o inverno seco de 2021, que é muito diferente do resto da série, e concentra quase todos os picos. Nos dias fora desse período o erro é bem menor. Os picos provavelmente dependem de fatores que não estão nas entradas, como queimadas e inversões térmicas.

**O MAPE de 134% do NO não indica que o modelo é ruim?** Não necessariamente. O NO tem muitos zeros e valores próximos de zero, e qualquer erro pequeno vira um percentual enorme. O R² de 0,746 e o RMSE bem menor que o da interpolação mostram que a reconstrução funciona.

**Por que a média de 3 dias tem coeficiente negativo?** É efeito da multicolinearidade: ela tem correlação de 0,817 com o MP2,5 de hoje, e os dois coeficientes dividem a mesma informação. O sinal individual deixa de ter interpretação direta; o que importa é o efeito conjunto.

**Se há multicolinearidade, por que a Ridge escolheu um λ pequeno?** O VIF fica perto de 4, o que é uma multicolinearidade moderada; costuma preocupar acima de 5 ou 10. A validação deixa um de fora escolheu o λ que minimiza o erro de previsão, e com esse nível de correlação um encolhimento pequeno já é suficiente.

**As condições de Gauss-Markov falharam. Isso invalida a regressão?** Não. A heterocedasticidade e as caudas pesadas não tornam os coeficientes viesados; elas afetam os erros padrão e os testes. Por isso não escolhemos o modelo por testes t, e sim pelo erro de previsão em janelas fora da amostra.

**Como vocês sabem que o preenchimento do Desafio B está certo, se o valor real é desconhecido?** Medimos o erro em lacunas artificiais: escondemos valores conhecidos com o mesmo tamanho das lacunas reais, reconstruímos e comparamos. Repetimos isso 20 vezes por período, e os números do teste vêm de horas que o modelo nunca viu.

**A PG é reprodutível?** Sim. As sementes são fixas e a previsão final é a mediana de cinco sementes, o que também reduz a variação entre execuções. Rodar o script de novo gera os mesmos números.

**Como trataram o vento faltante?** O vento falta em blocos longos, de até 55 dias. Os modelos principais não usam vento, e quando alguma entrada falta, a Ridge imputa a mediana do treino. A PG com todas as entradas, que usava o vento, foi justamente a que sobreajustou.

**Por que média simples e não uma combinação ponderada?** Pesos estimados exigiriam mais dados de validação e poderiam sobreajustar. A média simples é robusta e já reduz a variância quando os erros dos dois modelos não são iguais, o que vimos no MP2,5 e no MP10.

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
