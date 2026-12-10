# Roteiro da apresentação: Desafio EV com programação genética

João Gabriel de Morais Bezerra e Breno Ortiz Nalin. LSNIA, Laboratório de Simulações Numéricas e Inteligência Artificial. 11 de dezembro de 2026.

A apresentação tem 15 slides e no máximo 10 minutos; o roteiro soma cerca de 9 minutos e 40 segundos. O João apresenta o problema e os dois métodos (slides 1 a 7, cerca de 4 minutos e 40 segundos) e o Breno apresenta a combinação, a escolha do modelo e os resultados (slides 8 a 15, cerca de 5 minutos). Os slides foram enxugados para mostrar só o coração da solução, com apenas quatro equações: a formulação de cada desafio, a Ridge e a equação encontrada pela PG. As falas abaixo são sugestões curtas; vale ensaiar com cronômetro pelo menos uma vez. A numeração segue as páginas do PDF. Depois das referências há dois slides extras (16 e 17) com a comparação com um gradient boosting (LightGBM); eles não entram nos 10 minutos e só devem ser abertos se perguntarem.

## Parte 1: João (slides 1 a 7, cerca de 4 min 40 s)

### Slide 1. Capa (20 s)

Bom dia. Eu sou o João, este é o Breno, e somos do LSNIA. Vamos apresentar a nossa solução para os Desafios A e B, em que combinamos regressão Ridge e programação genética para prever e reconstruir séries de poluentes.

### Slide 2. Os dois desafios (40 s)

O Desafio A é prever o MP2,5 de amanhã usando só o que foi medido até hoje, em 1375 dias de 2018 a 2022, com 5,7% de faltantes e o vento ausente em blocos de até 55 dias. O Desafio B é preencher lacunas de até 6 horas em seis poluentes, em 1752 horas de 2024.

### Slide 3. Desafio A: o problema (40 s)

Tratamos o problema como a busca por uma função: o MP2,5 de amanhã é f das entradas de hoje mais um erro. As entradas vêm todas do passado: o MP2,5 de hoje, médias de 3 e 7 dias, a variação de um dia, a umidade e a época do ano. O objetivo é a f que erra menos em dias que o modelo nunca viu.

### Slide 4. Desafio B: o problema (45 s)

No B partimos da interpolação linear da lacuna e aprendemos uma correção g, que usa a hora do dia, o perfil horário, os outros poluentes e a posição dentro da lacuna. Como não sabemos o valor real nas lacunas, escondemos blocos de 2 a 6 horas que já conhecemos e medimos o quanto conseguimos recuperar.

### Slide 5. Como resolvemos (35 s)

Seguimos as etapas pedidas: carregar e mapear os faltantes, dividir no tempo sem embaralhar, ajustar só no treino, escolher na validação com uma regra fixada antes e avaliar no teste com R², RMSE e MAPE. Tudo roda em um único script, em cerca de dois minutos.

### Slide 6. Regressão Ridge (50 s)

O primeiro método é a Ridge: uma regressão linear com uma penalidade no tamanho dos coeficientes, que tem solução direta. Usamos porque as entradas andam juntas; o MP2,5 de hoje e a média de 3 dias têm correlação de 0,82, e sem a penalidade os coeficientes ficam instáveis. O peso da penalidade, o lambda, é escolhido automaticamente por validação.

### Slide 7. Programação genética (50 s)

O segundo método é a programação genética. Cada candidato é uma equação em forma de árvore, montada com operações simples. Ao longo de 40 gerações, as melhores equações são selecionadas, cruzadas e mutadas, e equações grandes são penalizadas para que o resultado continue legível. A PG busca a forma da equação e os coeficientes saem por mínimos quadrados. A previsão final é a mediana de cinco execuções. Passo para o Breno.

## Parte 2: Breno (slides 8 a 15, cerca de 5 min)

### Slide 8. Ridge + PG (35 s)

A Ridge resolve bem a parte linear e a PG procura a parte não linear. Por isso também testamos a média das duas previsões: como os dois modelos erram de jeitos diferentes, a média tende a ser mais estável. As três opções competem, e a validação decide qual entra.

### Slide 9. Escolha do modelo (50 s)

No Desafio A, validamos em 8 janelas no tempo, sempre treinando com o passado. Usamos a regra de 1 erro padrão: entre modelos empatados, fica o mais simples. A PG com todas as entradas teve o menor erro, mas a diferença estava dentro do empate, então a escolhida foi a Ridge sem vento, mais simples. No B, um método complexo só entra se reduzir o erro em pelo menos 2%. As regras foram fixadas antes de olhar o teste.

### Slide 10. Desafio A: resultados (50 s)

No teste, a Ridge teve R² de 0,585 e RMSE de 7,93, contra 0,496 e 8,73 da persistência, que repete o valor de hoje. E a regra se confirmou: a PG com todas as entradas, que tinha vencido a validação, caiu no teste, um caso de sobreajuste. A limitação são os picos do inverno seco de 2021, que ficam subestimados.

### Slide 11. Equações encontradas (40 s)

Este é o diferencial da PG: a equação. Duas execuções independentes chegaram sozinhas a esta mesma equação, simplificada pelo SymPy. A leitura é direta: o MP2,5 de hoje e a tendência de alta aumentam a previsão; umidade e verão diminuem. A Ridge aponta na mesma direção.

### Slide 12. Desafio B: resultados (50 s)

No B, em todos os poluentes o erro cai bastante em relação à interpolação linear; no O₃, o RMSE cai de 19,1 para 11,0, com R² de 0,932. A média Ridge mais PG foi escolhida para O₃, MP2,5 e MP10, e a Ridge para os outros três. Ao todo preenchemos 324 horas.

### Slide 13. Desafio B: o que aprendemos (40 s)

As correções têm sentido físico: a do O₃ diminui com o NO, que consome ozônio, e a do MP2,5 acompanha o MP10 e o CO, que vêm das mesmas fontes. O NO tem MAPE alto por causa dos zeros, mas o R² de 0,75 mostra que a reconstrução é útil.

### Slides 14 e 15. Conclusões e referências (30 s)

Os dois desafios viraram uma busca pela função que erra menos. A Ridge dá uma solução direta e estável, e a PG entrega equações legíveis. No A a Ridge venceu e a PG redescobriu a mesma relação; no B a média das duas foi a melhor em três poluentes. O próximo passo é prever melhor os picos do inverno seco. O código está no GitHub e as referências no último slide. Obrigado.

## Perguntas prováveis e respostas

Os slides não mostram os detalhes matemáticos; as respostas abaixo servem para responder de forma oral, curta e segura, sem abrir novas frentes.

**Por que programação genética e não uma rede neural ou XGBoost?** Testamos um gradient boosting (LightGBM, configuração padrão) com as mesmas entradas e os mesmos cortes. No Desafio A a nossa Ridge venceu: R² de 0,585 e RMSE de 7,93, contra no máximo 0,521 e 8,51 do LightGBM, que só ganhou no MAPE (35% contra 41%). Árvores não preveem acima do que viram no treino, e o teste tem os picos do inverno seco; com cerca de mil dias, um modelo linear regularizado é mais estável. No Desafio B o LightGBM seria melhor nos gases (O₃ de 11,0 para 8,9; NO de 10,7 para 8,4; NO₂ de 9,8 para 9,3) e pior em MP2,5 e CO, o que apontamos como próximo passo. Além disso, a PG devolve equações legíveis, que mostraram sentido físico. Se precisar, abram os slides 16 e 17.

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
