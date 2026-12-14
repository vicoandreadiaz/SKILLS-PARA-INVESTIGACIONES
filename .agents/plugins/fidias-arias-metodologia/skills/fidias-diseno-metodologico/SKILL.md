---
name: fidias-diseno-metodologico
description: >-
  Define y justifica el nivel (exploratorio, descriptivo o explicativo) y el diseño de investigación (documental, de campo o experimental) en correspondencia con el problema y las variables según Fidias G. Arias (Cap. 2.2–2.5 y Cap. 9.2 sec. 3.1–3.2).
---

# Nivel y Diseño de Investigación (Cap. 2 y Cap. 3 del Proyecto)

Usa esta skill (y delega en el subagente `agente-diseno-metodologico`) una vez definidas la formulación del problema, los objetivos, las hipótesis (si aplican) y la operacionalización de variables.

## 1. Selección del Nivel de Investigación (Cap. 2.2, pp. 23–26)
- **Exploratorio:** Objeto desconocido o poco estudiado; sirve para precisar el problema o conducir al planteamiento de una hipótesis.
- **Descriptivo:** Caracterización de un hecho, fenómeno, individuo o grupo. Se subdivide en:
  - *Medición de variables independientes* (analiza cada variable de forma autónoma; sin hipótesis explícitas).
  - *Investigación correlacional* (determina el grado de relación o asociación no causal entre dos o más variables).
- **Explicativo:** Busca el porqué de los hechos estableciendo relaciones **causa–efecto** (determinando causas —*post facto*— o efectos —*experimental*— mediante prueba de hipótesis).

## 2. Selección del Diseño de Investigación (Cap. 2.3–2.5, pp. 27–36)
La estrategia depende del **origen de los datos** y de la **manipulación o no de condiciones**:

1. **Diseño Documental (datos secundarios):**
   - Modalidades: *Monográfica*, *Estudios de medición de variables independientes a partir de datos secundarios* y *Correlacional a partir de datos secundarios*.
   - Sigue las 8 etapas sugeridas (Cap. 2.3.3, p. 31).
2. **Diseño de Campo (datos primarios, no experimental, sin manipular variables):**
   - Modalidades: *Encuesta* (transversal/transeccional), *Panel* (longitudinal en el mismo grupo), *Estudio de casos* (intensivo), *Ex post facto* (indaga causas después de ocurrido el hecho; nivel explicativo) y *Censo* (totalidad de la población).
3. **Diseño Experimental (manipulación de variable independiente para observar efectos en la dependiente; netamente explicativo):**
   - *Preexperimental:* escaso control (p. ej. `G O1 X O2`).
   - *Cuasiexperimental:* grupos intactos sin asignación aleatoria (`Ge I | O1 | X | O2` vs. `Gc I | O1 | --- | O2`).
   - *Experimental puro:* grupos de comparación + asignación aleatoria (`Ge A` y `Gc A`), controlando **validez interna** y **validez externa**.

## 3. Esquema Visual del Diseño y Persistencia
- Si el diseño es experimental o cuasiexperimental (o requiere mapa metodológico), genera el esquema gráfico con:
  ```powershell
  .\.venv\Scripts\python.exe scripts\visualizar_operacionalizacion.py --design investigacion\00-gestion\diseno-metodologico.json --output-dir investigacion\esquemas
  ```
- Persiste el resultado en `investigacion/00-gestion/diseno-metodologico.json` y `diseno-metodologico.md`.
