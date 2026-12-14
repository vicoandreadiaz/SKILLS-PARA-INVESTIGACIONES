---
name: fidias-marco-teorico-fuentes
description: >-
  Estructura la búsqueda documental bilingüe (ES/EN), la elaboración de fichas de antecedentes y bases teóricas, la definición de términos básicos y el control de citas para el Capítulo 2 según Fidias G. Arias (Caps. 2.3.3 y 9.2 sec. 2.1–2.3).
---

# Marco Teórico y Recopilación Bilingüe de Fuentes

Usa esta skill para construir los apartados **2.1 Antecedentes**, **2.2 Bases teóricas** y **2.3 Definición de términos básicos** del proyecto, en coordinación con el subagente `agente-busqueda-fuentes`.

## Flujo Metodológico

1. **Delegación al agente de fuentes (`agente-busqueda-fuentes`):**
   - Pasa como insumo `investigacion/00-gestion/brief-investigador.json`, el problema formulado y las variables tentativas.
   - Exige búsqueda tanto en **español** como en **inglés**, clasificando fuentes documentales **primarias vs. secundarias** y su soporte (impresas, audiovisuales, electrónicas; Cap. 2.3.1, pp. 28–29).
2. **Antecedentes de la investigación (Cap. 9.2 sec. 2.1, pp. 106–107):**
   - Selecciona estudios previos reales vinculados directamente con el problema (tesis, trabajos de ascenso, artículos científicos).
   - **Regla clave:** Nunca confundas antecedentes con la historia cronológica de la empresa, institución o fenómeno.
   - Usa la plantilla `plantillas/ficha-antecedente.md` y exige en cada uno: autor(es), año, objetivo, metodología, principales hallazgos y aporte al proyecto.
3. **Bases teóricas (Cap. 9.2 sec. 2.2, p. 107):**
   - Organiza los apartados en función de las variables o ejes temáticos del problema.
   - Ubica el problema en un enfoque teórico concreto, contrasta posiciones de distintos autores y justifica la postura asumida.
   - **Regla clave:** Después de cada cita textual o de referencia, incluye obligatoriamente un **análisis o comentario explicativo** propio.
4. **Definición de términos básicos (Cap. 9.2 sec. 2.3, p. 108):**
   - Define con precisión contextual únicamente los vocablos, conceptos o variables inmersos en el problema y objetivos (no es un glosario genérico al final de la obra).
5. **Trazabilidad en `investigacion/01-fuentes/`:**
   - Toda fuente usada debe quedar registrada en `referencias.json` y `bibliografia-apa-upel.md` con DOI/URL y fecha de consulta verificada.
