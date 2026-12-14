---
name: fidias-operacionalizacion-variables
description: >-
  Ejecuta la operacionalización de variables en sus tres etapas (definición conceptual, real/dimensiones y operacional/indicadores), asigna naturaleza, función causal y niveles de medición según Fidias G. Arias (Cap. 5), y genera esquemas visuales SVG/PNG y cuadros institucionales.
---

# Operacionalización de Variables y Esquemas Visuales (Cap. 5)

Usa esta skill para construir el **Sistema de Variables**, el **Cuadro de Operacionalización** (apartado **2.5 Variables**) y sus **esquemas visuales**.

## Flujo de Operacionalización

1. **Identificación y tipificación de cada variable (Cap. 5.2, pp. 58–60):**
   - **Naturaleza:** Cuantitativa (*discreta* o *continua*) vs. Cualitativa/categórica (*dicotómica* o *policotómica*).
   - **Complejidad:** *Simple* (se manifiesta directamente mediante un indicador o unidad de medida, sin dimensiones) vs. *Compleja* (requiere descomponerse en mínimo dos dimensiones).
   - **Función causal** *(si aplica relación explicativa o cuasi/experimental)*: Independiente (`VI`), Dependiente (`VD`), Interviniente (a controlar) y Extraña/ajena.
2. **Las 3 etapas de operacionalización (Cap. 5.4, pp. 63–64):**
   - **Etapa 1 — Definición nominal, conceptual o constitutiva:** Significado teórico respaldado por autor y año.
   - **Etapa 2 — Definición real:** Descomposición de la variable compleja en sus **dimensiones** constitutivas.
   - **Etapa 3 — Definición operacional:** Determinación de **indicadores** concretos, medibles u observables por dimensión (de los cuales nacerán los ítems del instrumento, sin confundir indicadores con opciones de respuesta; Cap. 5.3, p. 62) e indicación del instrumento.
3. **Asignación del nivel de medición (Cap. 5.5, pp. 64–66):**
   - **Nominal:** Categorías sin orden ni vínculo jerárquico (solo frecuencias).
   - **Ordinal:** Categorías con orden jerárquico sin magnitud de intervalo (frecuencias/rangos).
   - **Por intervalos:** Escala cuantitativa con intervalos iguales sin cero absoluto (cálculos estadísticos paramétricos aplicables).
   - **De razón:** Escala cuantitativa con intervalos iguales y cero absoluto real que indica ausencia total de la variable.

## Persistencia y Esquema Visual Automático

1. Guarda la definición estructurada en `investigacion/00-gestion/variables.json` y el cuadro documental en `investigacion/00-gestion/operacionalizacion.md` (usando `plantillas/matriz-operacionalizacion.md`).
2. **Genera siempre el esquema visual jerárquico** (`Variable → Dimensiones → Indicadores → Nivel de medición / Ítems`) ejecutando:
   ```powershell
   .\.venv\Scripts\python.exe scripts\visualizar_operacionalizacion.py --input investigacion\00-gestion\variables.json --output-dir investigacion\esquemas
   ```
3. Verifica que se hayan generado `investigacion/esquemas/operacionalizacion.svg` y `operacionalizacion.png` sin texto recortado ni cajas superpuestas, e insértalos en `operacionalizacion.md` y en el Capítulo 2 del proyecto.
