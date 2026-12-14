# Fórmulas de Tamaño Muestral y Tabla de Harvard (Fidias G. Arias, Cap. 7.3, pp. 88–90)

## 1. Requisitos previos (7.3.1, p. 88)
Solo aplicar fórmulas si:
1. El objetivo es estimar la **media poblacional** o la **proporción poblacional**.
2. El muestreo es **probabilístico o aleatorio**.
3. Se dispone de **varianza (`S²`)** o **proporción (`p`, `q`)** mediante antecedentes o prueba piloto.
4. Se ha definido el **nivel de confianza** (`Zc = 2` para 95% → `Zc² = 4`; `Zc = 3` para 99% → `Zc² = 9` según la convención didáctica del libro, o `1.96`/`2.58` si se exige precisión estándar).
5. Se ha fijado el **margen de error** (`e`, usualmente 1% a 5%).
6. Se ha establecido si la población es **finita** o **infinita**.

## 2. Fórmulas
- **Media poblacional (finita):** `n = (N · Zc² · S²) / (N · e² + Zc² · S²)`
- **Media poblacional (infinita):** `n = (Zc² · S²) / e²`
- **Proporción poblacional (finita):** `n = (N · Zc² · p · q) / ((N - 1) · e² + Zc² · p · q)`
- **Proporción poblacional (infinita):** `n = (Zc² · p · q) / e²`

## 3. Tabla de Harvard (95% de confianza, p = 50%, Ramírez 2010, p. 90)

| Tamaño población (N) | ±1% | ±2% | ±3% | ±4% | ±5% | ±6% |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | — | — | — | — | 222 | 83 |
| 1.000 | — | — | — | 385 | 286 | 91 |
| 1.500 | — | — | 638 | 441 | 316 | 94 |
| 2.000 | — | — | 714 | 476 | 333 | 95 |
| 2.500 | — | 1.250 | 760 | 500 | 345 | 97 |
| 3.000 | — | 1.364 | 811 | 517 | 353 | 98 |
| 3.500 | — | 1.458 | 843 | 530 | 359 | 98 |
| 4.000 | — | 1.538 | 870 | 541 | 364 | 98 |
| 4.500 | — | 1.607 | 891 | 519 | 36* | 98 |
| 5.000 | — | 1.667 | 909 | 556 | 370 | 98 |
| 6.000 | — | 1.765 | 938 | 568 | 375 | 98 |
| 7.000 | — | 1.842 | 949 | 574 | 378 | 98 |
| 8.000 | — | 1.905 | 976 | 580 | 381 | 99 |
| 9.000 | — | 1.957 | 989 | 584 | 383 | 99 |
| 10.000 | 5.000 | 2.000 | 1.000 | 588 | 385 | 99 |
| 15.000 | 6.000 | 2.143 | 1.034 | 600 | 390 | 99 |
| 20.000 | 6.667 | 2.222 | 1.053 | 606 | 392 | 100 |
| 25.000 | 7.143 | 2.273 | 1.064 | 610 | 394 | 100 |
| 50.000 | 8.333 | 2.381 | 1.087 | 617 | 397 | 100 |
| 100.000 | 9.091 | 2.439 | 1.099 | 621 | 398 | 100 |
| … (infinita) | 10.000 | 2.500 | 1.111 | 625 | 400 | 100 |

*\*Nota textual:* En el texto impreso original (p. 90) figura `36` en la fila `4500 / ±5%` (errata tipográfica del libro entre `364` y `370`, donde el cálculo correspondería a ~367).
