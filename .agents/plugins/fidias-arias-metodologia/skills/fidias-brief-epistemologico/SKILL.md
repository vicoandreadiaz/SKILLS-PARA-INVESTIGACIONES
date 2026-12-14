---
name: fidias-brief-epistemologico
description: >-
  Ejecuta el Brief inicial para el investigador mediante preguntas estructuradas en la interfaz o en terminal para determinar si el problema propuesto constituye verdadero conocimiento científico verificable o si es una idea idílica, metafísica o meramente práctica imposible de investigar (Fidias Arias, Caps. 1, 2.1, 3.1 y 7.1).
---

# Brief Epistemológico para el Investigador

Activa esta skill **siempre al iniciar el diseño de una investigación** o cuando `investigacion/00-gestion/brief-investigador.json` no exista o no tenga dictamen `VIABLE`.

## Propósito del Filtro
Antes de invertir tiempo en marco teórico o diseño, valida que la idea del investigador cumpla la demarcación científica de **Fidias G. Arias**:
1. **Conocimiento científico vs. vulgar/especulativo/idílico (Cap. 1.2, pp. 14–16):** Verificable, objetivo, metódico, sistemático, explicativo/predictivo y falible.
2. **Investigación científica vs. actividad no científica (Cap. 1.3.1 y 2.1, pp. 17, 22):** No es simplemente programar un sistema, redactar un plan económico/social, crear un diseño instruccional o proponer una mejora sin diagnóstico previo ni evaluación empírica de efectividad.
3. **Problema de investigación vs. problema práctico (Cap. 3.1, pp. 37–39):** Debe traducirse en una interrogante cognoscitiva (*¿qué?, ¿cuál?, ¿por qué?, ¿cómo?*) sobre una realidad observable.
4. **8 Condiciones del problema + Factibilidad (Cap. 3.1.2, pp. 40–41; Cap. 7.1 rec. 2, p. 83):** Resoluble empíricamente mediante los sentidos o instrumentos de medición, aporta nuevo conocimiento, sin juicios de valor (*bueno/malo/mejor/peor*), sin respuesta binaria (*sí/no*) y delimitado en espacio, tiempo y población accesible.

## Modos de Ejecución

### Modo A — Interfaz conversacional inmediata (cuando el investigador abre la sesión en Antigravity)
Formula las preguntas en dos bloques breves usando `ask_question` (para criterios cerrados/taxonómicos) y preguntas abiertas concisas:
1. **Objeto y propósito:** ¿Qué tema o fenómeno deseas estudiar y qué esperas obtener (nuevo conocimiento verificable, diagnóstico, relación entre variables o un producto/sistema práctico)?
2. **Referente empírico (detección de ideas idílicas):** ¿Qué hechos, sujetos, documentos o datos concretos y observables permiten medir o verificar este fenómeno en la realidad? ¿Existe acceso real a ellos dentro de tu tiempo y recursos?
3. **Delimitación y pregunta preliminar:** Indica espacio geográfico/institucional, período temporal y población/unidad de análisis, más la interrogante tentativa.

Luego ejecuta el validador determinista con las respuestas estructuradas para persistir el dictamen:
```powershell
.\.venv\Scripts\python.exe scripts\brief_investigador.py --from-json investigacion\00-gestion\brief-input.json
```

### Modo B — Interfaz interactiva de terminal
Cuando el investigador prefiera responder directamente desde consola (o validar en modo interactivo):
```powershell
.\.venv\Scripts\python.exe scripts\brief_investigador.py
```

## Salidas y Regla de Compuerta
El script genera `investigacion/00-gestion/brief-investigador.json` y `investigacion/00-gestion/brief-investigador.md` con uno de tres veredictos:
- **`VIABLE`**: Entra en el marco de conocimiento científico investigable. Habilita pasar a `fidias-problema-objetivos` y al `agente-busqueda-fuentes`.
- **`REFORMULABLE`**: Parte de un problema práctico o desarrollo tecnológico válido, pero debe transformarse en pregunta cognoscitiva (diagnóstico o evaluación de efectividad) o eliminar juicios de valor/respuestas sí-no.
- **`NO_VIABLE_IDILICO`**: Carece de verificabilidad empírica (metafísico, utópico, especulativo o inaccesible). **Detén el diseño** y ayuda al investigador a aterrizar el objeto de estudio a fenómenos observables antes de continuar.
