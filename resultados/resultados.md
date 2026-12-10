# Resultados (gerado por desafio_pg.py)

## Desafio A: previsão diária de MP2,5 (D+1)


### A.1 Séries e faltantes

1375 dias de 2018-07-17 a 2022-04-21; passo temporal: {'1 d': 1374}. MP2,5 medido em 1297 dias. Teste (20% finais) a partir de 2021-07-21.

| coluna | faltantes | % faltante | maior lacuna (dias) | média | desvio | mín | máx |
|---|---|---|---|---|---|---|---|
| mp25 | 78 | 5.67 | 15 | 18.42 | 11.09 | 3.21 | 79.54 |
| temp | 0.00 | 0.00 | 0.00 | 20.63 | 3.32 | 8.23 | 30.97 |
| ur | 0.00 | 0.00 | 0.00 | 68.33 | 10.25 | 30.96 | 91.08 |
| pres | 0.00 | 0.00 | 0.00 | 927.02 | 3.36 | 917.56 | 938.25 |
| vel_vento | 106 | 7.71 | 55 | 1.81 | 0.62 | 0.08 | 4.19 |
| dir_vento | 106 | 7.71 | 55 | 167.49 | 94.17 | 0.41 | 359.69 |
| rad | 0.00 | 0.00 | 0.00 | 743.65 | 262.99 | 68.05 | 1321.29 |
| chuva | 0.00 | 0.00 | 0.00 | 0.18 | 0.46 | 0.00 | 5.93 |
| alt_cl | 0.00 | 0.00 | 0.00 | 517.42 | 131.53 | 153.68 | 995.07 |


### A.2 Validação cronológica (média de 4 janelas do desenvolvimento)

Escolhido na validação, antes do teste: **PG (todas as entradas)**.

| modelo | R² | RMSE | MAPE (%) |
|---|---|---|---|
| PG (todas as entradas) | 0.401 | 6.972 | 38.400 |
| PG (memória 7d) | 0.388 | 7.141 | 40.805 |
| Ridge (sem vento) | 0.353 | 7.288 | 41.583 |
| Ridge + PG no resíduo | 0.352 | 7.288 | 39.909 |
| PG (sem vento) | 0.346 | 7.329 | 41.886 |
| Persistência | 0.188 | 8.240 | 42.231 |


### A.3 Teste final (20% finais, só dias com MP2,5 medido)

| modelo | n | R² | RMSE | MAPE (%) | escolhido |
|---|---|---|---|---|---|
| Persistência | 247 | 0.496 | 8.734 | 43.178 |  |
| Ridge (sem vento) | 247 | 0.585 | 7.925 | 40.867 |  |
| PG (sem vento) | 247 | 0.557 | 8.186 | 42.200 |  |
| PG (memória 7d) | 247 | 0.569 | 8.072 | 41.166 |  |
| PG (todas as entradas) | 247 | 0.533 | 8.399 | 39.886 | sim |
| Ridge + PG no resíduo | 247 | 0.589 | 7.887 | 40.396 |  |


### A.4 Programas evoluídos (PG, 5 sementes; previsão = mediana)

- (aptidão 0.472, 15 nós) `MP2,5(amanhã) = 15.07 + 3.925 * max((((cos_dir + sen_dir) - vel_vento) + (ultimo_mp25 - (cos_ano - rad))), (media_7d + delta_1d))`
- (aptidão 0.473, 16 nós) `MP2,5(amanhã) = 25.39 + -3.655 * (((max(cos_ano, ur) - ultimo_mp25) - min(tanh(delta_1d), cos_dir)) - min(min(sen_dir, cos_dir), media_3d))`
- (aptidão 0.576, 1 nós) `MP2,5(amanhã) = 18.62 + 7.031 * ultimo_mp25`
- (aptidão 0.527, 11 nós) `MP2,5(amanhã) = 18.62 + -2.585 * (ur + ((pres / -1.58) + (alt_cl + (ultimo_mp25 / -0.541))))`
- (aptidão 0.485, 13 nós) `MP2,5(amanhã) = 20.67 + 3.537 * ((max(sen_dir, delta_1d) + min(media_3d, cos_dir)) + (min(pres, cos_dir) + ultimo_mp25))`


## Desafio B: reconstrução de lacunas horárias


### B.1 Séries e faltantes

1752 horas de 2024-06-11 00:00:00 a 2024-08-22 23:00:00; passo: {'1 h': 1751}. Treino até a hora 1152, validação da hora 1152 à 1392 e teste da hora 1392 ao fim.

| poluente | faltantes | % faltante | maior lacuna (h) | zeros | média | desvio |
|---|---|---|---|---|---|---|
| o3 | 54 | 3.08 | 6 | 0.00 | 36.90 | 35.30 |
| no | 54 | 3.08 | 5 | 271 | 16.55 | 21.98 |
| no2 | 54 | 3.08 | 5 | 0.00 | 30.56 | 18.41 |
| mp25 | 53 | 3.03 | 6 | 3 | 24.45 | 17.25 |
| mp10 | 55 | 3.14 | 6 | 0.00 | 80.68 | 54.43 |
| co | 54 | 3.08 | 6 | 18 | 601.20 | 375.11 |


### B.2 Validação (RMSE nas horas escondidas; complexo só entra se ganhar 2% ou mais)

| poluente | RMSE Perfil | RMSE Linear | RMSE Ridge | RMSE PG | ganho vs simples (%) | escolhido |
|---|---|---|---|---|---|---|
| o3 | 21.090 | 11.442 | 8.826 | 6.931 | 39.422 | PG |
| no | 19.464 | 19.732 | 13.648 | 14.974 | 29.879 | Ridge |
| no2 | 14.520 | 9.986 | 6.348 | 7.002 | 36.435 | Ridge |
| mp25 | 11.855 | 10.149 | 8.480 | 8.477 | 16.478 | PG |
| mp10 | 44.843 | 34.849 | 28.210 | 27.537 | 20.982 | PG |
| co | 382.263 | 326.108 | 191.790 | 220.694 | 41.188 | Ridge |


### B.3 Teste final, R²

| poluente | Linear | PG | Perfil | Ridge | escolhido |
|---|---|---|---|---|---|
| o3 | 0.796 | 0.936 | 0.791 | 0.919 | PG |
| no | 0.092 | 0.763 | 0.587 | 0.746 | Ridge |
| no2 | 0.496 | 0.774 | 0.560 | 0.830 | Ridge |
| mp25 | 0.731 | 0.805 | 0.130 | 0.814 | PG |
| mp10 | 0.786 | 0.832 | 0.030 | 0.847 | PG |
| co | 0.216 | 0.818 | 0.604 | 0.831 | Ridge |


### B.3 Teste final, RMSE

| poluente | Linear | PG | Perfil | Ridge | escolhido |
|---|---|---|---|---|---|
| o3 | 19.122 | 10.685 | 19.374 | 12.024 | PG |
| no | 20.203 | 10.319 | 13.620 | 10.696 | Ridge |
| no2 | 16.919 | 11.334 | 15.802 | 9.823 | Ridge |
| mp25 | 10.098 | 8.606 | 18.167 | 8.396 | PG |
| mp10 | 37.586 | 33.246 | 79.978 | 31.711 | PG |
| co | 342.174 | 164.913 | 243.168 | 158.974 | Ridge |


### B.3 Teste final, MAPE (%)

| poluente | Linear | PG | Perfil | Ridge | escolhido |
|---|---|---|---|---|---|
| o3 | 90.940 | 30.319 | 54.821 | 47.200 | PG |
| no | 218.778 | 110.416 | 157.733 | 134.147 | Ridge |
| no2 | 52.486 | 30.148 | 40.671 | 26.373 | Ridge |
| mp25 | 37.287 | 29.256 | 82.120 | 28.245 | PG |
| mp10 | 32.920 | 24.123 | 142.364 | 30.353 | PG |
| co | 57.202 | 31.072 | 40.207 | 31.682 | Ridge |


### B.4 Programas evoluídos (1ª semente; correção somada à interpolação linear)

324 valores preenchidos; faltantes restantes: 0.

- o3: `correção = -2.459 + 9.03 * (((perfil - linear) - tanh(no)) - (tanh(linear) - perfil))`
- no: `correção = -5.736 + 10.8 * max((perfil - linear), (log(1+|o3|) + ((perfil - linear) + co)))`
- no2: `correção = -14.68 + 3.117 * ((co + 2.49) * (1.97 - (linear - perfil)))`
- mp25: `correção = -2.758 + -5.51 * (linear - max(mp10, (mp10 + (co * mp10))))`
- mp10: `correção = -26.1 + 57.04 * max(min(co, mp25), max(0.32, min(perfil, mp25)))`
- co: `correção = -49.45 + -102.4 * ((linear - no) - (perfil - (linear - no2)))`
