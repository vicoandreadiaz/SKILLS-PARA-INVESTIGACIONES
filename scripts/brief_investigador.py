"""Brief inicial para el investigador y filtro epistemológico (Fidias G. Arias).

Evalúa si la idea de investigación pertenece al marco del conocimiento científico
verificable o si corresponde a un problema práctico, desarrollo tecnológico sin
indagación científica o una idea idílica/metafísica imposible de investigar.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

Veredicto = Literal["VIABLE", "REFORMULABLE", "NO_VIABLE_IDILICO"]

JUDGMENT_WORDS = {
    "bueno",
    "buena",
    "buenos",
    "buenas",
    "malo",
    "mala",
    "malos",
    "malas",
    "mejor",
    "mejores",
    "peor",
    "peores",
    "agradable",
    "desagradable",
    "perfecto",
    "perfecta",
    "ideal",
    "óptimo",
    "óptima",
    "excelente",
    "pésimo",
    "pésima",
    "superior",
    "inferior",
    "bonito",
    "feo",
}

BINARY_PREFIXES = (
    "es ",
    "son ",
    "existe ",
    "existen ",
    "hay ",
    "tiene ",
    "tienen ",
    "puede ",
    "pueden ",
    "contribuye ",
    "influye ",
    "afecta ",
    "incide ",
    "mejora ",
    "produce ",
    "genera ",
    "permite ",
    "sirve ",
)

INTERROGATIVE_HINTS = (
    "qué",
    "que ",
    "cuál",
    "cuales",
    "cuáles",
    "cómo",
    "como ",
    "por qué",
    "cuánto",
    "cuánta",
    "cuántos",
    "cuántas",
    "en qué medida",
    "de qué manera",
)

IDYLLIC_HINTS = (
    "alma",
    "reencarnación",
    "vida después de la muerte",
    "después de la muerte",
    "inmortalidad",
    "utopía",
    "utópico",
    "felicidad absoluta",
    "verdad absoluta",
    "definitiva",
    "todo el universo",
    "todos los seres humanos de la historia",
    "telepatía",
    "milagro",
    "sobrenatural",
    "destino cósmico",
)


class BriefInput(BaseModel):
    """Datos recopilados en el Brief inicial del investigador."""

    investigador: str = Field(min_length=1)
    area: str = Field(min_length=1)
    tema_general: str = Field(min_length=1)
    tema_especifico: str = Field(min_length=1)
    tema_delimitado: str = Field(min_length=1)
    situacion_observada: str = Field(min_length=1)
    pregunta_inicial: str = Field(min_length=1)
    espacio: str = Field(min_length=1)
    tiempo: str = Field(min_length=1)
    poblacion: str = Field(default="No aplica / por definir según diseño documental")
    verificable_empiricamente: bool
    evidencia_empirica: str = Field(default="")
    aporta_nuevo_conocimiento: bool
    tipo_actividad: Literal[
        "investigacion_cientifica",
        "problema_practico",
        "desarrollo_tecnologico_o_plan",
        "especulacion_o_metafisica",
    ]
    acceso_viable_datos: bool
    tiempo_y_recursos_suficientes: bool
    observaciones_recursos: str = Field(default="")


class BriefAssessment(BaseModel):
    """Resultado completo del filtro epistemológico de Fidias Arias."""

    fecha_evaluacion: str
    datos: BriefInput
    veredicto: Veredicto
    puntaje_criterios: int
    total_criterios: int
    fallas_criticas: list[str]
    alertas_reformulacion: list[str]
    diagnostico: str
    acciones_recomendadas: list[str]


def _normalize_question(question: str) -> str:
    cleaned = question.strip().lower()
    return cleaned.lstrip("¿").strip()


def _detect_judgment_words(question: str) -> list[str]:
    tokens = re.findall(r"[a-záéíóúüñ]+", question.lower())
    return sorted({tok for tok in tokens if tok in JUDGMENT_WORDS})


def _looks_binary_question(question: str) -> bool:
    norm = _normalize_question(question)
    if any(norm.startswith(hint) for hint in INTERROGATIVE_HINTS):
        return False
    return norm.startswith(BINARY_PREFIXES)


def _detect_idyllic_markers(datos: BriefInput) -> list[str]:
    combined = " ".join(
        [
            datos.tema_delimitado,
            datos.situacion_observada,
            datos.pregunta_inicial,
            datos.evidencia_empirica,
        ]
    ).lower()
    return [marker for marker in IDYLLIC_HINTS if marker in combined]


def evaluar_brief(datos: BriefInput) -> BriefAssessment:
    """Evalúa un BriefInput contra las condiciones de Fidias G. Arias (Caps. 1, 2.1, 3.1.2, 7.1)."""
    fallas_criticas: list[str] = []
    alertas: list[str] = []
    acciones: list[str] = []
    criterios_ok = 0
    total_criterios = 7

    idyllic_hits = _detect_idyllic_markers(datos)

    # 1. Verificabilidad empírica (Cap. 3.1.2, cond. 1 y Cap. 1.2)
    if not datos.verificable_empiricamente or not datos.evidencia_empirica.strip():
        fallas_criticas.append(
            "Carece de referente empírico observable o medible (Cap. 3.1.2, cond. 1)."
        )
    elif datos.tipo_actividad == "especulacion_o_metafisica" or idyllic_hits:
        detalle = f" Indicadores detectados: {', '.join(idyllic_hits)}." if idyllic_hits else ""
        fallas_criticas.append(
            "El objeto se ubica en el plano especulativo, metafísico o idílico y no en el conocimiento científico verificable (Cap. 1.2 y 3.1.2)."
            + detalle
        )
    else:
        criterios_ok += 1

    # 2. Aporte de nuevo conocimiento (Cap. 3.1.2, cond. 2)
    if not datos.aporta_nuevo_conocimiento:
        fallas_criticas.append(
            "No genera nuevo conocimiento sobre una realidad desconocida o insuficientemente explicada (Cap. 3.1.2, cond. 2)."
        )
    else:
        criterios_ok += 1

    # 3. Naturaleza científica vs. problema práctico o desarrollo sin indagación (Cap. 1.3.1, 2.1 y 3.1)
    if datos.tipo_actividad == "investigacion_cientifica":
        criterios_ok += 1
    elif datos.tipo_actividad == "problema_practico":
        alertas.append(
            "Se planteó como problema práctico y no como pregunta de conocimiento (Cap. 3.1, pp. 38–39)."
        )
        acciones.append(
            "Transformar el problema práctico en una interrogante cognoscitiva (¿cuáles son las causas?, ¿cuál es la relación?, ¿cuál fue la tasa?)."
        )
    elif datos.tipo_actividad == "desarrollo_tecnologico_o_plan":
        alertas.append(
            "El desarrollo de software, prototipos o planes por sí solo no constituye investigación científica (Cap. 2.1, p. 22)."
        )
        acciones.append(
            "Incorporar investigación previa (diagnóstico empírico de necesidades) o posterior (evaluación/prueba experimental de efectividad del sistema o plan)."
        )

    # 4. Forma interrogativa (Cap. 3.1.2, cond. 5)
    if "?" not in datos.pregunta_inicial and "¿" not in datos.pregunta_inicial:
        alertas.append(
            "La formulación preliminar no está redactada de manera interrogativa (Cap. 3.1.2, cond. 5)."
        )
        acciones.append("Redactar el problema central como pregunta explícita.")
    else:
        criterios_ok += 1

    # 5. Neutralidad valorativa (Cap. 3.1.2, cond. 6)
    juicios = _detect_judgment_words(datos.pregunta_inicial)
    if juicios:
        alertas.append(
            f"La pregunta contiene términos con juicios de valor ({', '.join(juicios)}) prohibidos por la cond. 6 (p. 40)."
        )
        acciones.append(
            "Sustituir juicios subjetivos por variables medibles (p. ej., mayor, menor, alto, bajo, grado de, relación entre)."
        )
    else:
        criterios_ok += 1

    # 6. Pregunta abierta no dicotómica sí/no (Cap. 3.1.2, cond. 7)
    if _looks_binary_question(datos.pregunta_inicial):
        alertas.append(
            "La interrogante induce una respuesta binaria 'sí' o 'no' (Cap. 3.1.2, cond. 7, pp. 40–41)."
        )
        acciones.append(
            "Reformular iniciando con '¿Cuál es...', '¿Cómo incide...' o '¿Qué relación existe...'."
        )
    else:
        criterios_ok += 1

    # 7. Delimitación y factibilidad real de acceso/recursos (Cap. 3.3 y Cap. 7.1 rec. 2)
    if not datos.acceso_viable_datos or not datos.tiempo_y_recursos_suficientes:
        alertas.append(
            "Limitación severa de acceso a datos/población o insuficiencia de tiempo y recursos (Cap. 7.1, pp. 82–83)."
        )
        acciones.append(
            "Reducir la delimitación espacial/temporal a una población finita y accesible compatible con los recursos disponibles."
        )
    else:
        criterios_ok += 1

    if fallas_criticas:
        veredicto: Veredicto = "NO_VIABLE_IDILICO"
        diagnostico = (
            "La propuesta NO supera el filtro epistemológico de Fidias Arias: carece de base empírica "
            "verificable o cae en especulación/idealización imposible de contrastar científicamente."
        )
        acciones.insert(
            0,
            "Replantear por completo el objeto de estudio hacia fenómenos, variables o documentos observables y medibles antes de redactar objetivos.",
        )
    elif alertas:
        veredicto = "REFORMULABLE"
        diagnostico = (
            "La temática posee sustento empírico potencial, pero la formulación o alcance actual "
            "requiere ajustes metodológicos antes de iniciar el Anteproyecto."
        )
    else:
        veredicto = "VIABLE"
        diagnostico = (
            "La propuesta cumple las condiciones de conocimiento científico verificable, delimitación "
            "y factibilidad exigidas por Fidias G. Arias. Queda habilitada para pasar a Problema/Objetivos y Búsqueda de Fuentes."
        )
        acciones.append(
            "Iniciar búsqueda bilingüe de antecedentes (`agente-busqueda-fuentes`) y formalizar Capítulo 1 (`fidias-problema-objetivos`)."
        )

    return BriefAssessment(
        fecha_evaluacion=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        datos=datos,
        veredicto=veredicto,
        puntaje_criterios=criterios_ok,
        total_criterios=total_criterios,
        fallas_criticas=fallas_criticas,
        alertas_reformulacion=alertas,
        diagnostico=diagnostico,
        acciones_recomendadas=acciones,
    )


def render_brief_markdown(assessment: BriefAssessment) -> str:
    """Genera el documento Markdown institucional del Brief para el Investigador."""
    d = assessment.datos
    fallas_md = (
        "\n".join(f"- {item}" for item in assessment.fallas_criticas)
        if assessment.fallas_criticas
        else "- Ninguna."
    )
    alertas_md = (
        "\n".join(f"- {item}" for item in assessment.alertas_reformulacion)
        if assessment.alertas_reformulacion
        else "- Ninguna."
    )
    acciones_md = "\n".join(
        f"{idx}. {act}" for idx, act in enumerate(assessment.acciones_recomendadas, start=1)
    )

    return f"""# Brief para el Investigador — Dictamen Epistemológico

> **Evaluación generada:** {assessment.fecha_evaluacion}  
> **Base metodológica:** Fidias G. Arias (*El Proyecto de Investigación*, Caps. 1, 2.1, 3.1–3.3 y 7.1).

## 1. Datos Generales y Embudo Temático
- **Investigador(es):** {d.investigador}
- **Área disciplinar:** {d.area}
- **Tema general:** {d.tema_general}
- **Tema específico:** {d.tema_especifico}
- **Tema delimitado:** {d.tema_delimitado}

## 2. Planteamiento Preliminar y Delimitación
- **Situación o vacío observado:** {d.situacion_observada}
- **Interrogante preliminar:** {d.pregunta_inicial}
- **Espacio:** {d.espacio}
- **Tiempo / período:** {d.tiempo}
- **Población / unidad de análisis:** {d.poblacion}

## 3. Filtro Epistemológico y de Viabilidad
- **Verificabilidad empírica:** {"Sí" if d.verificable_empiricamente else "No"} — {d.evidencia_empirica or "Sin especificar"}
- **Aporta nuevo conocimiento:** {"Sí" if d.aporta_nuevo_conocimiento else "No"}
- **Naturaleza del planteamiento:** `{d.tipo_actividad}`
- **Acceso real a datos/fuentes:** {"Sí" if d.acceso_viable_datos else "No"}
- **Tiempo y recursos suficientes:** {"Sí" if d.tiempo_y_recursos_suficientes else "No"} ({d.observaciones_recursos or "Sin notas adicionales"})

## 4. Dictamen del Brief
- **Veredicto:** `{assessment.veredicto}`
- **Criterios cumplidos:** {assessment.puntaje_criterios} / {assessment.total_criterios}
- **Diagnóstico:** {assessment.diagnostico}

### Fallas Críticas (Imposibilidad o Carácter Idílico)
{fallas_md}

### Alertas de Reformulación Metodológica
{alertas_md}

### Acciones Recomendadas
{acciones_md}
"""


def run_interactive_terminal(console: Console) -> BriefInput:
    """Interfaz interactiva en terminal para aplicar el Brief al investigador."""
    console.print(
        Panel.fit(
            "[bold cyan]BRIEF PARA EL INVESTIGADOR — METODOLOGÍA FIDIAS G. ARIAS[/bold cyan]\n"
            "Filtro inicial para verificar si tu problema pertenece al verdadero conocimiento\n"
            "científico o si requiere reformulación por ser práctico, técnico o idílico.",
            border_style="cyan",
        )
    )

    investigador = Prompt.ask("1. Nombre del investigador o equipo")
    area = Prompt.ask("2. Área disciplinar (ej. Educación, Ingeniería, Salud, Administración)")
    tema_general = Prompt.ask("3. Tema general")
    tema_especifico = Prompt.ask("4. Tema específico")
    tema_delimitado = Prompt.ask("5. Tema delimitado (incluye contexto concreto)")
    situacion_observada = Prompt.ask("6. Describe brevemente el vacío de conocimiento o anomalía observada")
    pregunta_inicial = Prompt.ask("7. Escribe tu pregunta preliminar de investigación")
    espacio = Prompt.ask("8. Delimitación espacial (lugar, institución o región)")
    tiempo = Prompt.ask("9. Delimitación temporal (período o año)")
    poblacion = Prompt.ask(
        "10. Población o unidades de análisis (o 'Documental / No aplica')",
        default="Documental / No aplica",
    )

    verificable = Confirm.ask(
        "11. ¿Puede responderse mediante observación, medición o datos empíricos verificables?",
        default=True,
    )
    evidencia = ""
    if verificable:
        evidencia = Prompt.ask(
            "11b. ¿Qué datos, hechos, sujetos o documentos observables servirán de evidencia empírica?"
        )
    aporta = Confirm.ask(
        "12. ¿La respuesta aportará conocimiento nuevo (y no solo repetir información ya sabida)?",
        default=True,
    )

    console.print("\n[bold]13. ¿Cuál describe mejor el núcleo actual de tu planteamiento?[/bold]")
    console.print("  [1] Responder una interrogante científica sobre la realidad (investigación científica)")
    console.print("  [2] Resolver un problema operativo o social inmediato sin pregunta de conocimiento (problema práctico)")
    console.print("  [3] Construir un software, prototipo, programa o plan sin diagnóstico/evaluación (desarrollo/plan)")
    console.print("  [4] Reflexión filosófica pura, creencia o fenómeno no observable empíricamente (especulación/metafísica)")
    tipo_map = {
        "1": "investigacion_cientifica",
        "2": "problema_practico",
        "3": "desarrollo_tecnologico_o_plan",
        "4": "especulacion_o_metafisica",
    }
    choice = Prompt.ask("Selecciona una opción", choices=["1", "2", "3", "4"], default="1")
    tipo_actividad = tipo_map[choice]  # type: ignore[assignment]

    acceso = Confirm.ask(
        "14. ¿Tienes acceso real y autorizado a la población o fuentes documentales?",
        default=True,
    )
    recursos = Confirm.ask(
        "15. ¿Es viable ejecutarlo dentro de tu tiempo y recursos disponibles?",
        default=True,
    )
    obs_rec = Prompt.ask("16. Observaciones sobre recursos/acceso (opcional)", default="")

    return BriefInput(
        investigador=investigador,
        area=area,
        tema_general=tema_general,
        tema_especifico=tema_especifico,
        tema_delimitado=tema_delimitado,
        situacion_observada=situacion_observada,
        pregunta_inicial=pregunta_inicial,
        espacio=espacio,
        tiempo=tiempo,
        poblacion=poblacion,
        verificable_empiricamente=verificable,
        evidencia_empirica=evidencia,
        aporta_nuevo_conocimiento=aporta,
        tipo_actividad=tipo_actividad,  # type: ignore[arg-type]
        acceso_viable_datos=acceso,
        tiempo_y_recursos_suficientes=recursos,
        observaciones_recursos=obs_rec,
    )


def display_assessment(console: Console, assessment: BriefAssessment) -> None:
    """Muestra el dictamen en terminal con formato claro."""
    color_map = {
        "VIABLE": "green",
        "REFORMULABLE": "yellow",
        "NO_VIABLE_IDILICO": "red",
    }
    color = color_map[assessment.veredicto]

    table = Table(title="Resumen del Filtro Epistemológico", show_header=True, header_style="bold")
    table.add_column("Aspecto")
    table.add_column("Resultado")
    table.add_row("Tema delimitado", assessment.datos.tema_delimitado)
    table.add_row("Pregunta preliminar", assessment.datos.pregunta_inicial)
    table.add_row("Criterios cumplidos", f"{assessment.puntaje_criterios}/{assessment.total_criterios}")
    table.add_row("Veredicto", f"[bold {color}]{assessment.veredicto}[/bold {color}]")
    console.print(table)

    console.print(Panel(assessment.diagnostico, title="Diagnóstico", border_style=color))
    if assessment.fallas_criticas:
        console.print("[bold red]Fallas críticas:[/bold red]")
        for f in assessment.fallas_criticas:
            console.print(f"  • {f}")
    if assessment.alertas_reformulacion:
        console.print("[bold yellow]Alertas de reformulación:[/bold yellow]")
        for a in assessment.alertas_reformulacion:
            console.print(f"  • {a}")
    console.print("[bold]Siguientes pasos:[/bold]")
    for idx, act in enumerate(assessment.acciones_recomendadas, start=1):
        console.print(f"  {idx}. {act}")


def save_assessment(assessment: BriefAssessment, out_dir: Path) -> tuple[Path, Path]:
    """Guarda el JSON estructurado y el informe Markdown en la carpeta de gestión."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "brief-investigador.json"
    md_path = out_dir / "brief-investigador.md"

    json_payload = {
        "fecha_evaluacion": assessment.fecha_evaluacion,
        "veredicto": assessment.veredicto,
        "puntaje_criterios": assessment.puntaje_criterios,
        "total_criterios": assessment.total_criterios,
        "fallas_criticas": assessment.fallas_criticas,
        "alertas_reformulacion": assessment.alertas_reformulacion,
        "diagnostico": assessment.diagnostico,
        "acciones_recomendadas": assessment.acciones_recomendadas,
        **assessment.datos.model_dump(),
    }
    json_path.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(render_brief_markdown(assessment), encoding="utf-8")
    return json_path, md_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Brief inicial para el investigador basado en Fidias G. Arias."
    )
    parser.add_argument(
        "--from-json",
        type=Path,
        help="Ruta a un archivo JSON con las respuestas del investigador (modo automatizado).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("investigacion/00-gestion"),
        help="Directorio donde se guardan brief-investigador.json y .md",
    )
    args = parser.parse_args(argv)

    console = Console()
    if args.from_json:
        raw = json.loads(args.from_json.read_text(encoding="utf-8"))
        datos = BriefInput.model_validate(raw)
    else:
        datos = run_interactive_terminal(console)

    assessment = evaluar_brief(datos)
    json_path, md_path = save_assessment(assessment, args.output_dir)
    display_assessment(console, assessment)
    console.print(f"\n[dim]Guardado en: {json_path} y {md_path}[/dim]")
    return 0 if assessment.veredicto == "VIABLE" else 2


if __name__ == "__main__":
    sys.exit(main())
