# Reglas del Repositorio de Diseño Metodológico (Fidias G. Arias)

Este repositorio es una base genérica de orquestación para **diseño, planificación y redacción metodológica** de investigaciones científicas bajo el enfoque de Fidias G. Arias (*El Proyecto de Investigación*).

## Estándar Documental e Institucional

1. **Fuente canónica en Markdown (`.md`) + Estructurados (`.json`):** Todo documento metodológico (brief, fichas, anteproyecto, proyecto, instrumentos) se redacta y versiona en Markdown limpio en `investigacion/` y se respalda con datos estructurados JSON cuando alimenta automatizaciones (p. ej., `brief-investigador.json`, `variables.json`, `referencias.json`). No uses `.ipynb` como documento institucional principal.
2. **Entregables institucionales en PDF:** Compila los entregables finales (`02-anteproyecto/*.md`, `03-proyecto/*.md`) a PDF usando `scripts/compilar_pdf.py` (formato Carta, márgenes 4 cm superior/izquierdo y 3 cm inferior/derecho, 5 cm superior en inicio de capítulo, interlineado 1.5, tipografía Times New Roman 12 pt o serif equivalente, numeración inferior derecha y sangría francesa en referencias).
3. **Entorno Python:** Usa `uv run` (multiplataforma) o el entorno virtual `.venv` del proyecto (`.venv/Scripts/python.exe` en Windows, `.venv/bin/python` en Unix/macOS) para ejecutar los scripts de `scripts/` y `workflows/`.
4. **Compuerta de entrada obligatoria:** Antes de definir objetivos, marco teórico, diseño o anteproyecto, verifica que exista `investigacion/00-gestion/brief-investigador.json` con dictamen `VIABLE` (o `REFORMULABLE` ya corregido). Si no existe, ejecuta el flujo `/fidias-brief-epistemologico` o `scripts/brief_investigador.py`.
5. **Alcance actual (Planificación):** La v1 cubre exclusivamente la **etapa de planificación** (Brief → Problema → Marco Teórico y Antecedentes → Hipótesis → Operacionalización de Variables → Diseño Metodológico → Población y Muestra → Técnicas e Instrumentos → Anteproyecto / Proyecto). Todo el texto del anteproyecto y proyecto se redacta de modo **impersonal y en tiempo futuro** (Cap. 8.4 y 10.4).
