# Resultados (gerado por desafio_pg.py)

## Desafio A: previsão diária de MP2,5 (D+1)


### A.1 Séries e faltantes

1375 dias de 2018-07-17 a 2022-04-21; intervalo entre registros (h): [24]. MP2,5 medido em 1297 dias. Teste interno (20% finais) a partir de 2021-07-21.

|  | faltantes | % faltante | maior lacuna (dias) | zeros | média | desvio | mín | máx |
|---|---|---|---|---|---|---|---|---|
| mp25 | 78 | 5.67 | 15 | 0.00 | 18.42 | 11.09 | 3.21 | 79.54 |
| temp | 0.00 | 0.00 | 0.00 | 0.00 | 20.63 | 3.32 | 8.23 | 30.97 |
| ur | 0.00 | 0.00 | 0.00 | 0.00 | 68.33 | 10.25 | 30.96 | 91.08 |
| pres | 0.00 | 0.00 | 0.00 | 0.00 | 927.02 | 3.36 | 917.56 | 938.25 |
| vel_vento | 106 | 7.71 | 55 | 0.00 | 1.81 | 0.62 | 0.08 | 4.19 |
| dir_vento | 106 | 7.71 | 55 | 0.00 | 167.49 | 94.17 | 0.41 | 359.69 |
| rad | 0.00 | 0.00 | 0.00 | 0.00 | 743.65 | 262.99 | 68.05 | 1321.29 |
| chuva | 0.00 | 0.00 | 0.00 | 773 | 0.18 | 0.46 | 0.00 | 5.93 |
| alt_cl | 0.00 | 0.00 | 0.00 | 0.00 | 517.42 | 131.53 | 153.68 | 995.07 |


### A.2 Validação cronológica (média de 8 janelas, modelos do mais simples ao mais complexo)

Regra de 1 erro padrão: o mais simples com RMSE médio até 7.547. Escolhido antes do teste: **Ridge (sem vento)**.

| modelo | R² | RMSE | EP RMSE | MAPE (%) |
|---|---|---|---|---|
| Persistência | 0.162 | 7.975 | 1.145 | 42.077 |
| Ridge (sem vento) | 0.312 | 7.127 | 0.911 | 41.406 |
| PG (sem vento) | 0.325 | 7.118 | 0.949 | 41.788 |
| PG (memória 7d) | 0.349 | 6.962 | 0.927 | 41.037 |
| Média Ridge + PG (memória 7d) | 0.344 | 6.988 | 0.923 | 40.780 |
| PG (todas as entradas) | 0.370 | 6.729 | 0.819 | 37.082 |


### A.3 RMSE por janela de validação

| janela | Persistência | Ridge (sem vento) | PG (sem vento) | PG (memória 7d) | Média Ridge + PG (memória 7d) | PG (todas as entradas) |
|---|---|---|---|---|---|---|
| 2019-11-29 | 5.81 | 4.90 | 4.86 | 4.68 | 4.58 | 5.17 |
| 2020-02-12 | 4.55 | 5.02 | 4.74 | 4.86 | 4.92 | 4.04 |
| 2020-04-27 | 10.00 | 8.64 | 8.64 | 8.63 | 8.56 | 7.31 |
| 2020-07-11 | 12.80 | 11.42 | 11.47 | 11.23 | 11.27 | 10.12 |
| 2020-09-24 | 8.72 | 7.19 | 7.38 | 6.91 | 7.03 | 7.02 |
| 2020-12-08 | 4.43 | 4.20 | 3.93 | 4.10 | 4.13 | 4.53 |
| 2021-02-21 | 5.98 | 5.97 | 6.12 | 5.60 | 5.76 | 5.73 |
| 2021-05-07 | 11.51 | 9.68 | 9.80 | 9.69 | 9.65 | 9.90 |


### A.4 Teste interno (20% finais, só dias com MP2,5 medido)

Pico = dia com MP2,5 de pelo menos 33.1 µg/m³ (percentil 90 do treino).

| modelo | n | R² | RMSE | MAPE (%) | RMSE picos | viés picos | escolhido |
|---|---|---|---|---|---|---|---|
| Persistência | 247 | 0.496 | 8.734 | 43.178 | 15.525 | -5.621 |  |
| Ridge (sem vento) | 247 | 0.585 | 7.925 | 40.867 | 18.494 | -15.115 | sim |
| PG (sem vento) | 247 | 0.557 | 8.186 | 42.200 | 20.071 | -16.624 |  |
| PG (memória 7d) | 247 | 0.569 | 8.072 | 41.166 | 19.754 | -16.257 |  |
| Média Ridge + PG (memória 7d) | 247 | 0.580 | 7.967 | 40.794 | 19.107 | -15.686 |  |
| PG (todas as entradas) | 247 | 0.533 | 8.399 | 39.886 | 21.408 | -18.474 |  |


### A.5 Equações (Ridge e os 5 programas da PG; entradas padronizadas)

- `Ridge (sem vento): MP2,5(amanhã) = 18.62 +6.21*z(ultimo_mp25) -1.82*z(media_3d) -0.0202*z(idade_leitura) -2.04*z(ur) -0.731*z(sen_ano) -2.17*z(cos_ano)`
- `PG semente 0 (9 nós): MP2,5(amanhã) = 18.62 + 2.042 * (delta_1d - (cos_ano - (ultimo_mp25 + (ultimo_mp25 - ur))))`
- `PG semente 1 (7 nós): MP2,5(amanhã) = 18.62 + -2.569 * (ur - (ultimo_mp25 + (media_7d + delta_1d)))`
- `PG semente 2 (3 nós): MP2,5(amanhã) = 18.65 + -0.9203 * (ultimo_mp25 / idade_leitura)`
- `PG semente 3 (9 nós): MP2,5(amanhã) = 18.62 + -2.042 * ((((cos_ano + ur) - delta_1d) - ultimo_mp25) - ultimo_mp25)`
- `PG semente 4 (9 nós): MP2,5(amanhã) = 16.95 + 2.87 * (ultimo_mp25 + max(ultimo_mp25, (ultimo_mp25 + (delta_1d - cos_ano))))`


### A.6 Teste oficial (22/04/2022 a 31/03/2023; treino com todos os 1375 dias)

Modelo escolhido na validação, antes de ver estes dados: **Ridge (sem vento)**. Pico = MP2,5 de pelo menos 32.3 µg/m³.

| modelo | n | R² | RMSE | MAPE (%) | RMSE picos | viés picos | escolhido |
|---|---|---|---|---|---|---|---|
| Persistência | 336 | 0.279 | 9.122 | 45.296 | 14.480 | -6.269 |  |
| Ridge (sem vento) | 336 | 0.429 | 8.118 | 43.691 | 14.599 | -11.012 | sim |
| PG (sem vento) | 336 | 0.396 | 8.352 | 43.942 | 15.550 | -11.744 |  |
| PG (memória 7d) | 336 | 0.458 | 7.914 | 41.637 | 14.393 | -10.734 |  |
| Média Ridge + PG (memória 7d) | 336 | 0.447 | 7.987 | 42.583 | 14.479 | -10.873 |  |
| PG (todas as entradas) | 336 | 0.408 | 8.270 | 43.908 | 15.469 | -11.740 |  |


## Desafio B: reconstrução de lacunas horárias


### B.1 Séries e faltantes

1752 horas de 2024-06-11 00:00:00 a 2024-08-22 23:00:00; intervalo entre registros (h): [1]. Treino até a hora 1152, validação da hora 1152 à 1392 e teste da hora 1392 ao fim.

|  | faltantes | % faltante | maior lacuna (h) | zeros | média | desvio | mín | máx |
|---|---|---|---|---|---|---|---|---|
| o3 | 54 | 3.08 | 6 | 0.00 | 36.90 | 35.30 | 5 | 153 |
| no | 54 | 3.08 | 5 | 271 | 16.55 | 21.98 | 0.00 | 171 |
| no2 | 54 | 3.08 | 5 | 0.00 | 30.56 | 18.41 | 3 | 109 |
| mp25 | 53 | 3.03 | 6 | 3 | 24.45 | 17.25 | 0.00 | 204 |
| mp10 | 55 | 3.14 | 6 | 0.00 | 80.68 | 54.43 | 3 | 389 |
| co | 54 | 3.08 | 6 | 18 | 601.20 | 375.11 | 0.00 | 2864 |


### B.2 Validação (RMSE nas horas escondidas; complexo só entra se ganhar 2% ou mais)

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | ganho (%) | escolhido |
|---|---|---|---|---|---|---|---|
| o3 | 21.090 | 11.442 | 8.826 | 6.931 | 6.811 | 40.475 | Média Ridge + PG |
| no | 19.464 | 19.732 | 13.648 | 14.974 | 14.218 | 29.879 | Ridge |
| no2 | 14.520 | 9.986 | 6.348 | 7.002 | 6.542 | 36.435 | Ridge |
| mp25 | 11.855 | 10.149 | 8.480 | 8.477 | 7.900 | 22.163 | Média Ridge + PG |
| mp10 | 44.843 | 34.849 | 28.210 | 27.537 | 27.511 | 21.056 | Média Ridge + PG |
| co | 382.263 | 326.108 | 191.790 | 220.694 | 204.110 | 41.188 | Ridge |


### B.3 Teste interno, R²

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | escolhido |
|---|---|---|---|---|---|---|
| o3 | 0.791 | 0.796 | 0.919 | 0.936 | 0.932 | Média Ridge + PG |
| no | 0.587 | 0.092 | 0.746 | 0.763 | 0.765 | Ridge |
| no2 | 0.560 | 0.496 | 0.830 | 0.774 | 0.809 | Ridge |
| mp25 | 0.130 | 0.731 | 0.814 | 0.805 | 0.814 | Média Ridge + PG |
| mp10 | 0.030 | 0.786 | 0.847 | 0.832 | 0.843 | Média Ridge + PG |
| co | 0.604 | 0.216 | 0.831 | 0.818 | 0.837 | Ridge |


### B.3 Teste interno, RMSE

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | escolhido |
|---|---|---|---|---|---|---|
| o3 | 19.374 | 19.122 | 12.024 | 10.685 | 11.040 | Média Ridge + PG |
| no | 13.620 | 20.203 | 10.696 | 10.319 | 10.280 | Ridge |
| no2 | 15.802 | 16.919 | 9.823 | 11.334 | 10.423 | Ridge |
| mp25 | 18.167 | 10.098 | 8.396 | 8.606 | 8.403 | Média Ridge + PG |
| mp10 | 79.978 | 37.586 | 31.711 | 33.246 | 32.144 | Média Ridge + PG |
| co | 243.168 | 342.174 | 158.974 | 164.913 | 156.200 | Ridge |


### B.3 Teste interno, MAPE (%)

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | escolhido |
|---|---|---|---|---|---|---|
| o3 | 54.821 | 90.940 | 47.200 | 30.319 | 35.183 | Média Ridge + PG |
| no | 157.733 | 218.778 | 134.147 | 110.416 | 118.320 | Ridge |
| no2 | 40.671 | 52.486 | 26.373 | 30.148 | 26.809 | Ridge |
| mp25 | 82.120 | 37.287 | 28.245 | 29.256 | 28.077 | Média Ridge + PG |
| mp10 | 142.364 | 32.920 | 30.353 | 24.123 | 23.813 | Média Ridge + PG |
| co | 40.207 | 57.202 | 31.682 | 31.072 | 30.587 | Ridge |


### B.4 Teste oficial (horas vazias da série), R²

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | escolhido |
|---|---|---|---|---|---|---|
| o3 | 0.724 | 0.828 | 0.880 | 0.915 | 0.905 | Média Ridge + PG |
| no | 0.328 | 0.304 | 0.745 | 0.732 | 0.741 | Ridge |
| no2 | 0.670 | 0.589 | 0.878 | 0.844 | 0.871 | Ridge |
| mp25 | 0.064 | 0.542 | 0.746 | 0.590 | 0.706 | Média Ridge + PG |
| mp10 | 0.148 | 0.892 | 0.900 | 0.833 | 0.889 | Média Ridge + PG |
| co | -0.277 | -0.059 | 0.651 | 0.577 | 0.640 | Ridge |


### B.4 Teste oficial (horas vazias da série), RMSE

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | escolhido |
|---|---|---|---|---|---|---|
| o3 | 15.987 | 12.615 | 10.550 | 8.872 | 9.405 | Média Ridge + PG |
| no | 12.397 | 12.616 | 7.638 | 7.830 | 7.688 | Ridge |
| no2 | 12.697 | 14.172 | 7.708 | 8.725 | 7.930 | Ridge |
| mp25 | 17.020 | 11.902 | 8.867 | 11.258 | 9.540 | Média Ridge + PG |
| mp10 | 40.554 | 14.459 | 13.888 | 17.961 | 14.606 | Média Ridge + PG |
| co | 314.190 | 286.089 | 164.158 | 180.777 | 166.822 | Ridge |


### B.4 Teste oficial (horas vazias da série), MAPE (%)

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | escolhido |
|---|---|---|---|---|---|---|
| o3 | 39.099 | 38.113 | 33.713 | 21.715 | 22.946 | Média Ridge + PG |
| no | 116.076 | 94.064 | 125.521 | 131.501 | 127.926 | Ridge |
| no2 | 54.803 | 36.095 | 35.490 | 34.599 | 21.847 | Ridge |
| mp25 | 45.532 | 35.478 | 29.349 | 35.976 | 29.558 | Média Ridge + PG |
| mp10 | 54.584 | 15.167 | 13.855 | 14.385 | 11.387 | Média Ridge + PG |
| co | 60.881 | 42.348 | 31.312 | 31.035 | 30.206 | Ridge |


### B.5 Série completa e programas evoluídos (1ª semente; correção somada à interpolação linear)

324 valores preenchidos; faltantes restantes: 0.

- o3: `correção = -2.459 + 9.03 * (((perfil - linear) - tanh(no)) - (tanh(linear) - perfil))`
- no: `correção = -5.736 + 10.8 * max((perfil - linear), (log(1+|o3|) + ((perfil - linear) + co)))`
- no2: `correção = -14.68 + 3.117 * ((co + 2.49) * (1.97 - (linear - perfil)))`
- mp25: `correção = -2.758 + -5.51 * (linear - max(mp10, (mp10 + (co * mp10))))`
- mp10: `correção = -26.1 + 57.04 * max(min(co, mp25), max(0.32, min(perfil, mp25)))`
- co: `correção = -49.45 + -102.4 * ((linear - no) - (perfil - (linear - no2)))`
