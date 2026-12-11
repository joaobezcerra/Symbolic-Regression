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

Regra de 1 erro padrão pareada: o melhor modelo na validação é Média Ridge + RF + GB (ricas); vale o mais simples cuja diferença de RMSE para ele, janela a janela, não passa de 1 erro padrão. Escolhido antes do teste: **Média Ridge + RF + GB (ricas)**.

| modelo | R² | RMSE | EP RMSE | MAPE (%) | dif. vs melhor | EP dif. |
|---|---|---|---|---|---|---|
| Persistência | 0.162 | 7.975 | 1.145 | 42.077 | 1.784 | 0.405 |
| Ridge (sem vento) | 0.312 | 7.127 | 0.911 | 41.406 | 0.935 | 0.209 |
| Ridge (log, ricas) | 0.407 | 6.584 | 0.844 | 32.519 | 0.392 | 0.055 |
| PG (sem vento) | 0.325 | 7.118 | 0.949 | 41.788 | 0.926 | 0.231 |
| PG (memória 7d) | 0.349 | 6.962 | 0.927 | 41.037 | 0.770 | 0.215 |
| Média Ridge + PG (memória 7d) | 0.344 | 6.988 | 0.923 | 40.780 | 0.797 | 0.213 |
| PG (todas as entradas) | 0.370 | 6.729 | 0.819 | 37.082 | 0.537 | 0.100 |
| PG (log, ricas) | 0.315 | 6.919 | 0.814 | 35.909 | 0.727 | 0.133 |
| Random Forest (log, ricas) | 0.457 | 6.332 | 0.837 | 32.664 | 0.140 | 0.071 |
| Gradient Boosting (ricas) | 0.445 | 6.367 | 0.818 | 36.149 | 0.175 | 0.132 |
| Média Ridge + RF + GB (ricas) | 0.477 | 6.192 | 0.803 | 32.872 | 0.000 | 0.000 |


### A.3 RMSE por janela de validação

| janela | Persistência | Ridge (sem vento) | Ridge (log, ricas) | PG (sem vento) | PG (memória 7d) | Média Ridge + PG (memória 7d) | PG (todas as entradas) | PG (log, ricas) | Random Forest (log, ricas) | Gradient Boosting (ricas) | Média Ridge + RF + GB (ricas) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2019-11-29 | 5.81 | 4.90 | 4.51 | 4.86 | 4.68 | 4.58 | 5.17 | 4.90 | 4.51 | 4.47 | 4.32 |
| 2020-02-12 | 4.55 | 5.02 | 4.26 | 4.74 | 4.86 | 4.92 | 4.04 | 4.26 | 3.92 | 4.07 | 3.98 |
| 2020-04-27 | 10.00 | 8.64 | 7.33 | 8.64 | 8.63 | 8.56 | 7.31 | 7.29 | 6.94 | 7.77 | 6.89 |
| 2020-07-11 | 12.80 | 11.42 | 10.08 | 11.47 | 11.23 | 11.27 | 10.12 | 10.32 | 9.89 | 9.72 | 9.68 |
| 2020-09-24 | 8.72 | 7.19 | 6.50 | 7.38 | 6.91 | 7.03 | 7.02 | 7.00 | 6.57 | 5.72 | 6.06 |
| 2020-12-08 | 4.43 | 4.20 | 4.41 | 3.93 | 4.10 | 4.13 | 4.53 | 5.49 | 4.06 | 3.99 | 4.04 |
| 2021-02-21 | 5.98 | 5.97 | 5.57 | 6.12 | 5.60 | 5.76 | 5.73 | 5.85 | 5.18 | 5.82 | 5.28 |
| 2021-05-07 | 11.51 | 9.68 | 10.00 | 9.80 | 9.69 | 9.65 | 9.90 | 10.24 | 9.58 | 9.37 | 9.29 |


### A.4 Teste interno (20% finais, só dias com MP2,5 medido)

Pico = dia com MP2,5 de pelo menos 33.1 µg/m³ (percentil 90 do treino).

| modelo | n | R² | RMSE | MAPE (%) | RMSE picos | viés picos | escolhido |
|---|---|---|---|---|---|---|---|
| Persistência | 247 | 0.496 | 8.734 | 43.178 | 15.525 | -5.621 |  |
| Ridge (sem vento) | 247 | 0.585 | 7.925 | 40.867 | 18.494 | -15.115 |  |
| Ridge (log, ricas) | 247 | 0.521 | 8.507 | 36.157 | 22.195 | -19.204 |  |
| PG (sem vento) | 247 | 0.557 | 8.186 | 42.200 | 20.071 | -16.624 |  |
| PG (memória 7d) | 247 | 0.569 | 8.072 | 41.166 | 19.754 | -16.257 |  |
| Média Ridge + PG (memória 7d) | 247 | 0.580 | 7.967 | 40.794 | 19.107 | -15.686 |  |
| PG (todas as entradas) | 247 | 0.533 | 8.399 | 39.886 | 21.408 | -18.474 |  |
| PG (log, ricas) | 247 | 0.489 | 8.788 | 40.269 | 22.248 | -19.701 |  |
| Random Forest (log, ricas) | 247 | 0.457 | 9.062 | 35.936 | 25.569 | -21.879 |  |
| Gradient Boosting (ricas) | 247 | 0.525 | 8.475 | 36.871 | 22.180 | -17.587 |  |
| Média Ridge + RF + GB (ricas) | 247 | 0.520 | 8.522 | 35.509 | 23.008 | -19.557 | sim |


### A.5 Equações (Ridge e os 5 programas da PG; entradas padronizadas)

- `Ridge (sem vento): MP2,5(amanhã) = 18.62 +6.21*z(ultimo_mp25) -1.82*z(media_3d) -0.0202*z(idade_leitura) -2.04*z(ur) -0.731*z(sen_ano) -2.17*z(cos_ano)`
- `PG semente 0 (9 nós): MP2,5(amanhã) = 18.62 + 2.042 * (delta_1d - (cos_ano - (ultimo_mp25 + (ultimo_mp25 - ur))))`
- `PG semente 1 (7 nós): MP2,5(amanhã) = 18.62 + -2.569 * (ur - (ultimo_mp25 + (media_7d + delta_1d)))`
- `PG semente 2 (3 nós): MP2,5(amanhã) = 18.65 + -0.9203 * (ultimo_mp25 / idade_leitura)`
- `PG semente 3 (9 nós): MP2,5(amanhã) = 18.62 + -2.042 * ((((cos_ano + ur) - delta_1d) - ultimo_mp25) - ultimo_mp25)`
- `PG semente 4 (9 nós): MP2,5(amanhã) = 16.95 + 2.87 * (ultimo_mp25 + max(ultimo_mp25, (ultimo_mp25 + (delta_1d - cos_ano))))`


### A.6 Teste oficial (22/04/2022 a 31/03/2023; treino com todos os 1375 dias)

Modelo escolhido na validação, antes de ver estes dados: **Média Ridge + RF + GB (ricas)**. Pico = MP2,5 de pelo menos 32.3 µg/m³.

| modelo | n | R² | RMSE | MAPE (%) | RMSE picos | viés picos | escolhido |
|---|---|---|---|---|---|---|---|
| Persistência | 336 | 0.279 | 9.122 | 45.296 | 14.480 | -6.269 |  |
| Ridge (sem vento) | 336 | 0.429 | 8.118 | 43.691 | 14.599 | -11.012 |  |
| Ridge (log, ricas) | 336 | 0.474 | 7.795 | 33.100 | 15.842 | -11.203 |  |
| PG (sem vento) | 336 | 0.396 | 8.352 | 43.942 | 15.550 | -11.744 |  |
| PG (memória 7d) | 336 | 0.458 | 7.914 | 41.637 | 14.393 | -10.734 |  |
| Média Ridge + PG (memória 7d) | 336 | 0.447 | 7.987 | 42.583 | 14.479 | -10.873 |  |
| PG (todas as entradas) | 336 | 0.408 | 8.270 | 43.908 | 15.469 | -11.740 |  |
| PG (log, ricas) | 336 | 0.393 | 8.369 | 36.503 | 16.867 | -12.666 |  |
| Random Forest (log, ricas) | 336 | 0.456 | 7.924 | 33.539 | 16.709 | -13.563 |  |
| Gradient Boosting (ricas) | 336 | 0.478 | 7.764 | 35.714 | 15.066 | -10.449 |  |
| Média Ridge + RF + GB (ricas) | 336 | 0.489 | 7.681 | 33.388 | 15.662 | -11.739 | sim |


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

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | ganho (%) | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 21.090 | 11.442 | 8.220 | 9.308 | 7.793 | 6.696 | 6.739 | 6.842 | 6.612 | 42.207 | Média RF + ET |
| no | 19.464 | 19.732 | 11.897 | 12.054 | 11.759 | 6.225 | 6.313 | 8.456 | 6.213 | 68.080 | Média RF + ET |
| no2 | 14.520 | 9.986 | 5.959 | 6.982 | 6.153 | 5.400 | 4.793 | 4.702 | 5.009 | 52.914 | Média Ridge + ET |
| mp25 | 11.855 | 10.149 | 7.678 | 9.739 | 8.119 | 6.994 | 6.925 | 6.846 | 6.910 | 32.548 | Média Ridge + ET |
| mp10 | 44.843 | 34.849 | 27.020 | 28.589 | 27.568 | 23.591 | 24.056 | 24.700 | 23.737 | 32.305 | Random Forest |
| co | 382.263 | 326.108 | 169.517 | 208.230 | 182.810 | 201.198 | 200.551 | 178.814 | 200.262 | 48.018 | Ridge |


### B.3 Teste interno, R²

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 0.791 | 0.796 | 0.934 | 0.911 | 0.930 | 0.951 | 0.939 | 0.945 | 0.946 | Média RF + ET |
| no | 0.587 | 0.092 | 0.787 | 0.762 | 0.791 | 0.879 | 0.879 | 0.858 | 0.881 | Média RF + ET |
| no2 | 0.560 | 0.496 | 0.898 | 0.816 | 0.872 | 0.865 | 0.868 | 0.901 | 0.868 | Média Ridge + ET |
| mp25 | 0.130 | 0.731 | 0.803 | 0.474 | 0.712 | 0.766 | 0.813 | 0.849 | 0.799 | Média Ridge + ET |
| mp10 | 0.030 | 0.786 | 0.868 | 0.857 | 0.872 | 0.892 | 0.872 | 0.881 | 0.886 | Random Forest |
| co | 0.604 | 0.216 | 0.841 | 0.785 | 0.848 | 0.848 | 0.865 | 0.871 | 0.859 | Ridge |


### B.3 Teste interno, RMSE

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 19.374 | 19.122 | 10.850 | 12.605 | 11.230 | 9.419 | 10.448 | 9.941 | 9.826 | Média RF + ET |
| no | 13.620 | 20.203 | 9.783 | 10.336 | 9.690 | 7.387 | 7.391 | 7.980 | 7.301 | Média RF + ET |
| no2 | 15.802 | 16.919 | 7.627 | 10.230 | 8.520 | 8.746 | 8.672 | 7.507 | 8.659 | Média Ridge + ET |
| mp25 | 18.167 | 10.098 | 8.649 | 14.122 | 10.449 | 9.425 | 8.414 | 7.569 | 8.742 | Média Ridge + ET |
| mp10 | 79.978 | 37.586 | 29.511 | 30.752 | 29.018 | 26.634 | 29.027 | 27.968 | 27.436 | Random Forest |
| co | 243.168 | 342.174 | 154.220 | 179.427 | 150.468 | 150.747 | 141.800 | 138.624 | 144.958 | Ridge |


### B.3 Teste interno, MAPE (%)

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 54.821 | 90.940 | 46.635 | 52.972 | 45.262 | 23.853 | 24.465 | 28.818 | 23.534 | Média RF + ET |
| no | 157.733 | 218.778 | 117.985 | 121.089 | 115.237 | 59.735 | 57.994 | 83.336 | 58.523 | Média RF + ET |
| no2 | 40.671 | 52.486 | 24.878 | 29.979 | 25.574 | 24.018 | 23.413 | 20.406 | 23.563 | Média Ridge + ET |
| mp25 | 82.120 | 37.287 | 32.242 | 39.234 | 31.485 | 33.622 | 31.858 | 26.108 | 32.566 | Média Ridge + ET |
| mp10 | 142.364 | 32.920 | 27.393 | 24.427 | 24.425 | 31.854 | 38.547 | 30.435 | 35.021 | Random Forest |
| co | 40.207 | 57.202 | 31.672 | 33.025 | 30.314 | 30.526 | 29.540 | 29.306 | 29.860 | Ridge |


### B.4 Teste oficial (horas vazias da série), R²

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 0.724 | 0.828 | 0.930 | 0.866 | 0.913 | 0.970 | 0.962 | 0.951 | 0.967 | Média RF + ET |
| no | 0.328 | 0.304 | 0.744 | 0.775 | 0.773 | 0.892 | 0.894 | 0.841 | 0.894 | Média RF + ET |
| no2 | 0.670 | 0.589 | 0.927 | 0.843 | 0.898 | 0.951 | 0.947 | 0.944 | 0.951 | Média Ridge + ET |
| mp25 | 0.064 | 0.542 | 0.799 | 0.748 | 0.788 | 0.723 | 0.766 | 0.806 | 0.748 | Média Ridge + ET |
| mp10 | 0.148 | 0.892 | 0.911 | 0.942 | 0.932 | 0.922 | 0.915 | 0.925 | 0.920 | Random Forest |
| co | -0.277 | -0.059 | 0.714 | 0.569 | 0.682 | 0.782 | 0.794 | 0.793 | 0.791 | Ridge |


### B.4 Teste oficial (horas vazias da série), RMSE

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 15.987 | 12.615 | 8.069 | 11.121 | 8.956 | 5.268 | 5.941 | 6.736 | 5.552 | Média RF + ET |
| no | 12.397 | 12.616 | 7.647 | 7.164 | 7.197 | 4.973 | 4.911 | 6.020 | 4.913 | Média RF + ET |
| no2 | 12.697 | 14.172 | 5.967 | 8.768 | 7.049 | 4.883 | 5.078 | 5.220 | 4.910 | Média Ridge + ET |
| mp25 | 17.020 | 11.902 | 7.880 | 8.833 | 8.096 | 9.259 | 8.512 | 7.756 | 8.826 | Média Ridge + ET |
| mp10 | 40.554 | 14.459 | 13.108 | 10.616 | 11.432 | 12.265 | 12.828 | 12.034 | 12.459 | Random Forest |
| co | 314.190 | 286.089 | 148.776 | 182.413 | 156.892 | 129.926 | 126.138 | 126.479 | 127.161 | Ridge |


### B.4 Teste oficial (horas vazias da série), MAPE (%)

| poluente | Perfil | Linear | Ridge | PG | Média Ridge + PG | Random Forest | Extra Trees | Média Ridge + ET | Média RF + ET | escolhido |
|---|---|---|---|---|---|---|---|---|---|---|
| o3 | 39.099 | 38.113 | 23.373 | 55.609 | 36.051 | 13.434 | 15.176 | 18.172 | 14.181 | Média RF + ET |
| no | 116.076 | 94.064 | 82.066 | 109.921 | 91.941 | 64.143 | 68.562 | 71.242 | 66.334 | Média RF + ET |
| no2 | 54.803 | 36.095 | 26.797 | 35.390 | 22.274 | 23.577 | 25.950 | 24.906 | 24.752 | Média Ridge + ET |
| mp25 | 45.532 | 35.478 | 28.306 | 26.527 | 26.553 | 23.749 | 23.878 | 24.826 | 23.729 | Média Ridge + ET |
| mp10 | 54.584 | 15.167 | 15.542 | 12.681 | 13.279 | 13.189 | 13.968 | 13.497 | 13.525 | Random Forest |
| co | 60.881 | 42.348 | 26.131 | 31.672 | 26.927 | 20.011 | 20.137 | 21.472 | 19.881 | Ridge |


### B.5 Série completa e programas evoluídos (1ª semente; correção somada à interpolação linear)

324 valores preenchidos; faltantes restantes: 0.

- o3: `correção = -1.039 + 6.007 * (perfil - no2)`
- no: `correção = -4.278 + 11.76 * (max(perfil, -0.297) + (max(co, -0.42) - linear))`
- no2: `correção = 0.8092 + 7.297 * ((perfil - linear) + co)`
- mp25: `correção = -0.4055 + -9.019 * (linear - mp10)`
- mp10: `correção = -0.03558 + -10.63 * (((linear - mp25) + (linear - mp25)) - no2_1)`
- co: `correção = -19.27 + -107.1 * ((linear - no2) - ((no - linear) + perfil))`
