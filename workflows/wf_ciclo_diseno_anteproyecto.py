"""Workflow dinámico: Ciclo completo de diseño y redacción del Anteproyecto (Fidias Arias).

Coordina: Brief validado -> Fuentes ES/EN -> Operacionalización visual -> Diseño metodológico -> Anteproyecto PDF.
"""

import json
from pathlib import Path

brief_file = Path("investigacion/00-gestion/brief-investigador.json")
if not brief_file.exists():
    raise RuntimeError(
        "Falta investigacion/00-gestion/brief-investigador.json. Ejecuta primero el Brief del investigador."
    )

brief = json.loads(brief_file.read_text(encoding="utf-8"))
if brief.get("veredicto") != "VIABLE":
    raise RuntimeError(
        f"El Brief tiene veredicto '{brief.get('veredicto')}'. Reformula el problema hasta obtener VIABLE."
    )

tema = brief.get("tema_delimitado", "")
pregunta = brief.get("pregunta_inicial", "")

phase("1. Búsqueda bilingüe de fuentes (ES/EN)")
fuentes_res = await parallel(
    ["español", "inglés"],
    lambda lang: agent(
        f"Realiza arqueo bibliográfico en {lang} para el tema '{tema}' y pregunta '{pregunta}'. "
        "Registra fichas de antecedentes y bases teóricas en investigacion/01-fuentes/ con APA-UPEL.",
        schema={"type": "string"},
        role=f"Fuentes ({lang})",
        type_name="agente-busqueda-fuentes",
    ),
)
log("Fuentes ES/EN recopiladas.")

phase("2. Selección, análisis y definición del diseño metodológico")
diseno_res = await agent(
    "Analiza brief-investigador.json y variables.json (creando o validando la operacionalización y su esquema visual "
    "con `uv run python scripts/visualizar_operacionalizacion.py`). "
    "Define nivel, diseño, población/muestra y técnicas/instrumentos en investigacion/00-gestion/diseno-metodologico.md.",
    schema={"type": "string"},
    role="Arquitecto del diseño",
    type_name="agente-diseno-metodologico",
)
log(diseno_res)

phase("3. Redacción del Anteproyecto e integración PDF")
anteproyecto_res = await agent(
    "Redacta el Anteproyecto completo en investigacion/02-anteproyecto/anteproyecto.md (modo impersonal y futuro, "
    "normas APA-UPEL, citando solo fuentes en investigacion/01-fuentes/ e incrustando los esquemas de investigacion/esquemas/). "
    "Compila el entregable institucional ejecutando: "
    "`uv run python scripts/compilar_pdf.py --input investigacion/02-anteproyecto/anteproyecto.md "
    "--output investigacion/02-anteproyecto/anteproyecto.pdf --modo anteproyecto`",
    schema={"type": "string"},
    role="Redactor del anteproyecto",
    type_name="agente-redactor-anteproyecto",
)
log(anteproyecto_res)
