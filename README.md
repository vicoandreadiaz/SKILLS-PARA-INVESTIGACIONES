# Base de Orquestación Metodológica — Fidias G. Arias

Repositorio plantilla (*forkeable*) para **diseño, planificación y redacción metodológica** de investigaciones científicas basado en *El Proyecto de Investigación* de Fidias G. Arias, con entregables institucionales en **Markdown (`.md`) + PDF** y esquemas visuales automáticos.

## Cómo usar este repositorio (Fork o Clon para una nueva investigación)

1. **Haz un fork** (o usa este repositorio como base) y clónalo en tu máquina:
   ```bash
   git clone <URL_DE_TU_FORK>
   cd <NOMBRE_DEL_REPO>
   ```
2. **Prepara el entorno Python** (requiere Python 3.11+ y [`uv`](https://docs.astral.sh/uv/) o `venv`):
   ```bash
   uv sync --extra dev
   ```
   *(O en su defecto: `python -m venv .venv` e instala con `pip install -e ".[dev]"`).*
3. **Abre la carpeta en Antigravity** (el plugin `.agents/plugins/fidias-arias-metodologia/` se descubre automáticamente junto con las reglas, skills, subagentes y el hook `SessionStart`).
4. **Inicia el Brief para el Investigador:**
   - Desde la interfaz de chat al abrir la sesión (activado por el hook inicial o invocando `/fidias-brief-epistemologico`), o
   - Desde terminal:
     ```bash
     uv run fidias-brief
     ```

---

## Estructura del Repositorio

- [`AGENTS.md`](AGENTS.md): Reglas transversales de estándar documental y flujo metodológico.
- `.agents/plugins/fidias-arias-metodologia/`: Plugin portable de Antigravity con:
  - **9 Skills** metodológicas (`fidias-brief-epistemologico`, `fidias-problema-objetivos`, `fidias-marco-teorico-fuentes`, `fidias-hipotesis`, `fidias-operacionalizacion-variables`, `fidias-diseno-metodologico`, `fidias-poblacion-muestra`, `fidias-tecnicas-instrumentos`, `fidias-anteproyecto-y-formato-pdf`).
  - **3 Subagentes especializados:**
    - `agente-busqueda-fuentes` (arqueo bilingüe ES/EN y fichas APA-UPEL).
    - `agente-diseno-metodologico` (selección, análisis y definición del nivel, diseño, muestra e instrumentos).
    - `agente-redactor-anteproyecto` (redacción del anteproyecto/proyecto y compilación a PDF).
  - **Hook `SessionStart`** (`hooks.json` + `hooks/session_start.mjs`) que activa el **Brief del Investigador** al abrir una sesión sin brief validado.
- `scripts/`: Automatización en Python:
  - `brief_investigador.py`: Interfaz de terminal (`rich`) y validador JSON de cientificidad vs. ideas idílicas/prácticas.
  - `visualizar_operacionalizacion.py`: Generador vectorial SVG/PNG de esquemas de operacionalización de variables, diseños experimentales y Gantt.
  - `calcular_muestra.py`: Calculador de tamaño muestral y Tabla de Harvard (Cap. 7.3).
  - `compilar_pdf.py`: Compilador Markdown → Typst → PDF con normas APA-UPEL (márgenes 4-3-3-4 cm, 5 cm en inicio de capítulo, Times New Roman 12 pt, interlineado 1,5, numeración inferior derecha, sangría francesa).
- `workflows/`: Scripts de orquestación multi-agente para `run_workflow`.
- `plantillas/`: Plantillas Markdown reutilizables para brief, fichas, matrices, anteproyecto y proyecto completo.
- `investigacion/`: Espacio limpio de trabajo del estudio activo (`00-gestion/`, `01-fuentes/`, `02-anteproyecto/`, `03-proyecto/`, `04-instrumentos/`, `esquemas/`).

## Comandos Útiles

```bash
# 1. Brief inicial del investigador
uv run fidias-brief

# 2. Esquemas visuales de variables / diseño / Gantt
uv run fidias-esquema --input investigacion/00-gestion/variables.json --output-dir investigacion/esquemas

# 3. Calculador de muestra (Cap. 7.3)
uv run fidias-muestra --tipo proporcion --N 1000 --confianza 95 --error 5 --p 0.40

# 4. Compilar entregable institucional a PDF
uv run fidias-pdf --input investigacion/02-anteproyecto/anteproyecto.md --output investigacion/02-anteproyecto/anteproyecto.pdf --modo anteproyecto

# 5. Ejecutar pruebas automatizadas
uv run pytest -q
```
