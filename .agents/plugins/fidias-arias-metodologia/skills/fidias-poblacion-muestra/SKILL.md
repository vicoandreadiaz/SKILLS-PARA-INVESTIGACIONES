---
name: fidias-poblacion-muestra
description: >-
  Delimita la población objetivo y accesible, determina si procede muestreo o se omite (censo/documental monográfica/caso único), selecciona el tipo de muestreo probabilístico o no probabilístico y calcula el tamaño muestral según Fidias G. Arias (Cap. 7 y Cap. 9.2 sec. 3.3).
---

# Población y Muestra (Cap. 7)

Usa esta skill para estructurar el apartado **3.3 Población y muestra** del Marco Metodológico.

## 1. Delimitación y Clasificación de la Población (Cap. 7.1, pp. 81–83)
- **Población objetivo:** Conjunto finito o infinito de elementos con características comunes delimitadas por el problema y objetivo general.
- **Población finita:** Cantidad conocida con registro documental (estadísticamente < 100.000 unidades).
- **Población infinita:** Total desconocido sin registro posible (estadísticamente ≥ 100.000 unidades).
- **Población accesible (muestreada):** Porción finita de la población objetivo a la que realmente se tiene acceso.
- **Casos en los que NO se extrae muestra:**
  1. Cuando toda la población objetivo es accesible y manejable en su totalidad (se estudia toda la población accesible; explicar en el marco metodológico y omitir cálculo de muestra, Cap. 7.1 rec. 3, p. 83).
  2. Investigaciones **documentales monográficas** y **estudios de caso único** (se omite la sección *Población y muestra*; Cap. 9.2 p. 111).

## 2. Tipo de Muestreo (Cap. 7.2, pp. 83–86)
- **Probabilístico o aleatorio** (probabilidad conocida de selección):
  - *Azar simple*, *Azar sistemático* (`K = N / n`), *Estratificado* (estratos homogéneos, se extrae de todos los estratos) y *Por conglomerados* (unidades menores agrupadas, se seleccionan solo algunos conglomerados).
- **No probabilístico** (probabilidad desconocida):
  - *Casual o accidental*, *Intencional u opinático* (criterios preestablecidos) y *Por cuotas* (respetando proporciones de variables clave).

## 3. Cálculo del Tamaño de la Muestra (Cap. 7.3, pp. 86–90)
Antes de aplicar fórmulas de la sección 7.3, verifica los **6 requisitos obligatorios (7.3.1, p. 88)**: objetivo de estimar media o proporción poblacional, muestreo probabilístico, varianza o proporción previa disponible (antecedentes o piloto), nivel de confianza, margen de error y tipo de población (finita/infinita).

Ejecuta el script determinístico:
```powershell
.\.venv\Scripts\python.exe scripts\calcular_muestra.py --tipo proporcion --N 1000 --confianza 95 --error 5 --p 0.40
```
También puedes consultar la Tabla de Harvard en [tabla-harvard.md](./references/tabla-harvard.md).
