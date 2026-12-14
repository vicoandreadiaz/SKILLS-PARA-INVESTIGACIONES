"""Pruebas automatizadas del motor metodológico Fidias G. Arias."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from pypdf import PdfReader

from scripts.brief_investigador import BriefInput, evaluar_brief, save_assessment
from scripts.calcular_muestra import calcular_tamano_muestra
from scripts.compilar_pdf import compile_markdown_to_pdf
from scripts.visualizar_operacionalizacion import (
    ActividadGantt,
    CronogramaPayload,
    DimensionSpec,
    DisenoVisualPayload,
    GrupoExperimental,
    IndicadorSpec,
    VariableSpec,
    VariablesPayload,
    render_diseno_svg,
    render_gantt_svg,
    render_operacionalizacion_svg,
)


def test_brief_viable_vs_idilico_vs_reformulable(tmp_path: Path) -> None:
    viable_in = BriefInput(
        investigador="Equipo Prueba",
        area="Educación",
        tema_general="Rendimiento estudiantil",
        tema_especifico="Hábitos de lectura y rendimiento",
        tema_delimitado="Relación entre hábitos de lectura y rendimiento en Lenguaje en el Instituto X (2026)",
        situacion_observada="Se registra un alto índice de calificaciones bajas en Lenguaje.",
        pregunta_inicial="¿Cuál es la relación entre las horas semanales de lectura y el rendimiento académico en Lenguaje durante 2026?",
        espacio="Instituto X",
        tiempo="Año 2026",
        poblacion="Estudiantes de primer año",
        verificable_empiricamente=True,
        evidencia_empirica="Registros académicos y cuestionario de hábitos lectores.",
        aporta_nuevo_conocimiento=True,
        tipo_actividad="investigacion_cientifica",
        acceso_viable_datos=True,
        tiempo_y_recursos_suficientes=True,
    )
    res_v = evaluar_brief(viable_in)
    assert res_v.veredicto == "VIABLE"
    json_p, md_p = save_assessment(res_v, tmp_path)
    assert json_p.exists() and md_p.exists()

    idilico_in = viable_in.model_copy(
        update={
            "tema_delimitado": "La felicidad absoluta del alma humana después de la muerte",
            "pregunta_inicial": "¿Existe vida después de la muerte?",
            "verificable_empiricamente": False,
            "evidencia_empirica": "",
            "tipo_actividad": "especulacion_o_metafisica",
        }
    )
    res_i = evaluar_brief(idilico_in)
    assert res_i.veredicto == "NO_VIABLE_IDILICO"

    reform_in = viable_in.model_copy(
        update={
            "pregunta_inicial": "¿Contribuye el software a lograr el mejor rendimiento posible?",
            "tipo_actividad": "desarrollo_tecnologico_o_plan",
        }
    )
    res_r = evaluar_brief(reform_in)
    assert res_r.veredicto == "REFORMULABLE"
    assert any("juicios de valor" in a for a in res_r.alertas_reformulacion)


def test_calculo_muestra_ejemplo_fidias_arias() -> None:
    # Ejemplo exacto de Arias (Cap. 7.3, p. 90): N=1000, 95% (Zc=2), e=5%, p=0.40 -> n=278
    res = calcular_tamano_muestra("proporcion", N=1000, confianza=95, error_pct=5.0, p=0.40)
    assert res["n_redondeado"] == 278

    inf = calcular_tamano_muestra("proporcion", N=None, confianza=95, error_pct=5.0, p=0.50)
    assert inf["n_redondeado"] == 400


def test_esquemas_visuales_y_compilacion_pdf(tmp_path: Path) -> None:
    esquemas_dir = tmp_path / "esquemas"
    vars_payload = VariablesPayload(
        titulo_proyecto="Operacionalización — Actitud y Edad",
        variables=[
            VariableSpec(
                nombre="Actitud hacia el aprendizaje",
                naturaleza="Cualitativa/Ordinal",
                funcion_causal="Variable Dependiente",
                complejidad="Compleja",
                dimensiones=[
                    DimensionSpec(
                        nombre="Dimensión Cognitiva",
                        indicadores=[
                            IndicadorSpec(nombre="Juicios sobre la utilidad", nivel_medicion="Ordinal", items="1–3"),
                            IndicadorSpec(nombre="Creencias de autoeficacia", nivel_medicion="Ordinal", items="4–6"),
                        ],
                    ),
                    DimensionSpec(
                        nombre="Dimensión Afectiva",
                        indicadores=[
                            IndicadorSpec(nombre="Sentimientos hacia la materia", nivel_medicion="Ordinal", items="7–9"),
                        ],
                    ),
                ],
            ),
            VariableSpec(
                nombre="Edad del participante",
                naturaleza="Cuantitativa Discreta",
                complejidad="Simple",
                indicadores_directos=[
                    IndicadorSpec(nombre="Años cumplidos", nivel_medicion="Razón", items="Datos base"),
                ],
            ),
        ],
    )
    svg_v, png_v = render_operacionalizacion_svg(vars_payload, esquemas_dir)
    assert svg_v.exists() and "<svg" in svg_v.read_text(encoding="utf-8")
    assert png_v.exists() and png_v.read_bytes().startswith(b"\x89PNG")

    svg_d, png_d = render_diseno_svg(
        DisenoVisualPayload(
            nivel="Explicativo",
            diseno="Experimental",
            modalidad="Experimental puro (pretest-postest con dos grupos aleatorios)",
            poblacion_muestra="Estudiantes de 1er semestre (n=60)",
            tecnicas_instrumentos=["Encuesta escrita / Cuestionario validado"],
            grupos_experimentales=[
                GrupoExperimental(etiqueta="Ge A (Grupo experimental)", pretest="O1", tratamiento="X", postest="O2"),
                GrupoExperimental(etiqueta="Gc A (Grupo control)", pretest="O1", tratamiento="---", postest="O2"),
            ],
        ),
        esquemas_dir,
    )
    assert svg_d.exists() and png_d.exists()

    svg_g, png_g = render_gantt_svg(
        CronogramaPayload(
            meses=["ENE", "FEB", "MAR", "ABR"],
            actividades=[
                ActividadGantt(actividad="Arqueo bibliográfico ES/EN", inicio_mes=1, fin_mes=2),
                ActividadGantt(actividad="Diseño metodológico", inicio_mes=2, fin_mes=3),
                ActividadGantt(actividad="Redacción del anteproyecto", inicio_mes=3, fin_mes=4),
            ],
        ),
        esquemas_dir,
    )
    assert svg_g.exists() and png_g.exists()

    md_file = tmp_path / "anteproyecto.md"
    md_file.write_text(
        """---
titulo: "HÁBITOS DE LECTURA Y RENDIMIENTO ACADÉMICO"
subtitulo: "Anteproyecto de Investigación"
autor: "Investigador de Prueba"
tutor: ""
institucion: "Universidad Metodológica"
lugar_fecha: "Diciembre, 2026"
tipo_documento: "anteproyecto"
---

# HÁBITOS DE LECTURA Y RENDIMIENTO ACADÉMICO

## 1. Planteamiento y Formulación del Problema
Se estudiará la relación entre hábitos lectores y desempeño académico. ¿Cuál es la relación entre las horas de lectura y el rendimiento?

> Un problema de investigación es una pregunta o interrogante sobre algo que no se sabe o que se desconoce (Arias, 2012, p. 39).

## 2. Operacionalización de Variables

| Variable | Dimensión | Indicador | Nivel |
| :--- | :--- | :--- | :--- |
| Actitud | Cognitiva | Juicios sobre utilidad | Ordinal |

![Esquema de Operacionalización de Variables](esquemas/operacionalizacion.svg)

# REFERENCIAS
Arias, F. (2012). *El proyecto de investigación: Introducción a la metodología científica* (6a ed.). Caracas: Episteme.
""",
        encoding="utf-8",
    )
    pdf_out = tmp_path / "anteproyecto.pdf"
    compile_markdown_to_pdf(md_file, pdf_out, modo="anteproyecto", root_dir=tmp_path)
    assert pdf_out.exists()
    reader = PdfReader(str(pdf_out))
    assert len(reader.pages) >= 2
    full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "HÁBITOS DE LECTURA" in full_text
    assert "REFERENCIAS" in full_text


def test_plugin_y_hook_session_start(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parent.parent
    plugin_json = repo_root / ".agents/plugins/fidias-arias-metodologia/plugin.json"
    hooks_json = repo_root / ".agents/plugins/fidias-arias-metodologia/hooks.json"
    hook_script = repo_root / ".agents/plugins/fidias-arias-metodologia/hooks/session_start.mjs"

    assert json.loads(plugin_json.read_text(encoding="utf-8"))["name"] == "fidias-arias-metodologia"
    assert "SessionStart" in json.loads(hooks_json.read_text(encoding="utf-8"))["fidias-brief-inicial"]

    proc = subprocess.run(
        ["node", str(hook_script)],
        input=json.dumps({"cwd": str(tmp_path)}),
        text=True,
        capture_output=True,
        check=True,
    )
    out = json.loads(proc.stdout)
    msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "BRIEF DEL INVESTIGADOR REQUERIDO" in msg
