"""Generador de esquemas visuales institucionales (SVG/PNG) para Fidias G. Arias.

Genera diagramas vectoriales limpios y sin solapamientos para:
1. Operacionalización de variables (Variable -> Dimensiones -> Indicadores -> Medición/Ítems).
2. Esquema del diseño metodológico y notación experimental (G, O1, X, O2).
3. Cronograma de actividades / Diagrama de Gantt (Cap. 9.2 sec. 4.2, p. 112).
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import textwrap
from pathlib import Path
from typing import Any

import typst
from pydantic import BaseModel, Field


class IndicadorSpec(BaseModel):
    nombre: str
    nivel_medicion: str = "Por definir"
    items: str = ""
    instrumento: str = ""


class DimensionSpec(BaseModel):
    nombre: str
    indicadores: list[IndicadorSpec] = Field(default_factory=list)


class VariableSpec(BaseModel):
    nombre: str
    naturaleza: str = "Cuantitativa"
    funcion_causal: str = ""
    complejidad: str = "Compleja"
    definicion_conceptual: str = ""
    dimensiones: list[DimensionSpec] = Field(default_factory=list)
    indicadores_directos: list[IndicadorSpec] = Field(default_factory=list)


class VariablesPayload(BaseModel):
    titulo_proyecto: str = "Operacionalización de Variables"
    variables: list[VariableSpec]


class GrupoExperimental(BaseModel):
    etiqueta: str
    pretest: str = "O1"
    tratamiento: str = "X"
    postest: str = "O2"


class DisenoVisualPayload(BaseModel):
    titulo_proyecto: str = "Esquema del Diseño Metodológico"
    nivel: str
    diseno: str
    modalidad: str = ""
    poblacion_muestra: str = ""
    tecnicas_instrumentos: list[str] = Field(default_factory=list)
    grupos_experimentales: list[GrupoExperimental] = Field(default_factory=list)


class ActividadGantt(BaseModel):
    actividad: str
    inicio_mes: int = Field(ge=1)
    fin_mes: int = Field(ge=1)


class CronogramaPayload(BaseModel):
    titulo: str = "Cronograma de Actividades"
    meses: list[str]
    actividades: list[ActividadGantt]


def _wrap_lines(text: str, width: int) -> list[str]:
    clean = " ".join(text.split())
    if not clean:
        return [""]
    lines = textwrap.wrap(clean, width=width, break_long_words=True)
    return lines or [""]


def _svg_to_png(svg_path: Path, png_path: Path, ppi: float = 200.0) -> None:
    """Renderiza un archivo SVG a PNG de alta resolución mediante Typst sin dependencias del SO."""
    wrapper = (
        f'#set page(width: auto, height: auto, margin: 10pt, fill: white)\n'
        f'#image("{svg_path.name}")\n'
    )
    png_bytes = typst.compile(wrapper.encode("utf-8"), root=str(svg_path.parent), format="png", ppi=ppi)
    if isinstance(png_bytes, list):
        png_bytes = png_bytes[0]
    png_path.write_bytes(png_bytes)


def _draw_box(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[str],
    *,
    fill: str,
    stroke: str,
    text_color: str,
    font_size: int = 12,
    line_height: int = 16,
    bold_first: bool = False,
) -> None:
    parts.append(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="6" ry="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5" />'
    )
    total_text_h = len(lines) * line_height
    start_y = y + (h - total_text_h) / 2 + font_size * 0.85
    cx = x + w / 2
    for idx, line in enumerate(lines):
        weight = "bold" if (bold_first and idx == 0) else "normal"
        ly = start_y + idx * line_height
        parts.append(
            f'<text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" '
            f'font-family="Liberation Sans, Arial, sans-serif" font-size="{font_size}" '
            f'font-weight="{weight}" fill="{text_color}">{html.escape(line)}</text>'
        )


def _draw_connector(parts: list[str], x1: float, y1: float, x2: float, y2: float) -> None:
    mx = (x1 + x2) / 2
    parts.append(
        f'<path d="M {x1:.1f} {y1:.1f} H {mx:.1f} V {y2:.1f} H {x2:.1f}" '
        f'fill="none" stroke="#5A7184" stroke-width="1.5" marker-end="url(#arrow)" />'
    )


def render_operacionalizacion_svg(payload: VariablesPayload, out_dir: Path) -> tuple[Path, Path]:
    """Construye el árbol horizontal de operacionalización de variables en SVG y PNG."""
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "operacionalizacion.svg"
    png_path = out_dir / "operacionalizacion.png"

    col_x = {"var": 28, "dim": 270, "ind": 525, "med": 820}
    col_w = {"var": 200, "dim": 215, "ind": 255, "med": 210}
    gap_ind = 14
    gap_dim = 20
    gap_var = 32
    line_h = 16
    pad_y = 12

    # Calcular geometría completa antes de emitir SVG
    var_blocks: list[dict[str, Any]] = []
    cur_y = 92.0

    for var in payload.variables:
        var_label_lines = _wrap_lines(var.nombre, 22)
        meta_parts = [p for p in [var.funcion_causal, var.naturaleza, var.complejidad] if p]
        if meta_parts:
            var_label_lines.extend(_wrap_lines(" · ".join(meta_parts), 26))
        var_own_h = max(56.0, len(var_label_lines) * line_h + pad_y * 2)

        dim_specs: list[DimensionSpec] = (
            var.dimensiones
            if var.dimensiones
            else [DimensionSpec(nombre="Medición directa (variable simple)", indicadores=var.indicadores_directos)]
        )

        dim_blocks: list[dict[str, Any]] = []
        dim_y = cur_y
        for dim in dim_specs:
            dim_lines = _wrap_lines(dim.nombre, 24)
            dim_own_h = max(48.0, len(dim_lines) * line_h + pad_y * 2)

            ind_list = dim.indicadores or [IndicadorSpec(nombre="Indicador por definir")]
            ind_blocks: list[dict[str, Any]] = []
            ind_y = dim_y
            for ind in ind_list:
                ind_lines = _wrap_lines(ind.nombre, 29)
                med_text = f"Escala: {ind.nivel_medicion}"
                if ind.items:
                    med_text += f" | Ítems: {ind.items}"
                if ind.instrumento:
                    med_text += f" | {ind.instrumento}"
                med_lines = _wrap_lines(med_text, 24)
                row_h = max(
                    44.0,
                    len(ind_lines) * line_h + pad_y * 2,
                    len(med_lines) * line_h + pad_y * 2,
                )
                ind_blocks.append(
                    {
                        "y": ind_y,
                        "h": row_h,
                        "ind_lines": ind_lines,
                        "med_lines": med_lines,
                    }
                )
                ind_y += row_h + gap_ind

            children_span = (ind_y - gap_ind) - dim_y
            dim_block_h = max(dim_own_h, children_span)
            dim_box_y = dim_y + (dim_block_h - dim_own_h) / 2
            dim_blocks.append(
                {
                    "box_y": dim_box_y,
                    "box_h": dim_own_h,
                    "lines": dim_lines,
                    "inds": ind_blocks,
                    "is_simple": not bool(var.dimensiones),
                }
            )
            dim_y += dim_block_h + gap_dim

        var_span = (dim_y - gap_dim) - cur_y
        var_block_h = max(var_own_h, var_span)
        var_box_y = cur_y + (var_block_h - var_own_h) / 2
        var_blocks.append(
            {
                "box_y": var_box_y,
                "box_h": var_own_h,
                "lines": var_label_lines,
                "dims": dim_blocks,
            }
        )
        cur_y += var_block_h + gap_var

    total_w = 1060
    total_h = max(240.0, cur_y + 20.0)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h:.0f}" '
        f'viewBox="0 0 {total_w} {total_h:.0f}">',
        "<defs>",
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#5A7184" />',
        "</marker>",
        "</defs>",
        f'<rect width="{total_w}" height="{total_h:.0f}" fill="#FFFFFF" />',
        f'<text x="{total_w / 2}" y="34" text-anchor="middle" font-family="Liberation Sans, Arial, sans-serif" '
        f'font-size="18" font-weight="bold" fill="#1B365D">{html.escape(payload.titulo_proyecto)}</text>',
    ]

    headers = [
        ("var", "VARIABLE"),
        ("dim", "DIMENSIONES"),
        ("ind", "INDICADORES"),
        ("med", "MEDICIÓN E ÍTEMS"),
    ]
    for key, label in headers:
        hx = col_x[key]
        hw = col_w[key]
        parts.append(
            f'<rect x="{hx}" y="52" width="{hw}" height="26" rx="4" ry="4" fill="#1B365D" />'
        )
        parts.append(
            f'<text x="{hx + hw / 2:.1f}" y="69" text-anchor="middle" '
            f'font-family="Liberation Sans, Arial, sans-serif" font-size="11" font-weight="bold" fill="#FFFFFF">{label}</text>'
        )

    for vb in var_blocks:
        _draw_box(
            parts,
            col_x["var"],
            vb["box_y"],
            col_w["var"],
            vb["box_h"],
            vb["lines"],
            fill="#1B365D",
            stroke="#10243E",
            text_color="#FFFFFF",
            bold_first=True,
        )
        var_cy = vb["box_y"] + vb["box_h"] / 2

        for db in vb["dims"]:
            dim_cy = db["box_y"] + db["box_h"] / 2
            _draw_connector(parts, col_x["var"] + col_w["var"], var_cy, col_x["dim"], dim_cy)
            _draw_box(
                parts,
                col_x["dim"],
                db["box_y"],
                col_w["dim"],
                db["box_h"],
                db["lines"],
                fill="#2B547E" if not db["is_simple"] else "#4A6F93",
                stroke="#1B365D",
                text_color="#FFFFFF",
                bold_first=True,
            )

            for ib in db["inds"]:
                ind_cy = ib["y"] + ib["h"] / 2
                _draw_connector(parts, col_x["dim"] + col_w["dim"], dim_cy, col_x["ind"], ind_cy)
                _draw_box(
                    parts,
                    col_x["ind"],
                    ib["y"],
                    col_w["ind"],
                    ib["h"],
                    ib["ind_lines"],
                    fill="#E8EEF5",
                    stroke="#2B547E",
                    text_color="#10243E",
                )
                _draw_connector(parts, col_x["ind"] + col_w["ind"], ind_cy, col_x["med"], ind_cy)
                _draw_box(
                    parts,
                    col_x["med"],
                    ib["y"],
                    col_w["med"],
                    ib["h"],
                    ib["med_lines"],
                    fill="#F8FAFC",
                    stroke="#94A3B8",
                    text_color="#1E293B",
                    font_size=11,
                )

    parts.append("</svg>")
    svg_path.write_text("\n".join(parts), encoding="utf-8")
    _svg_to_png(svg_path, png_path)
    return svg_path, png_path


def render_diseno_svg(payload: DisenoVisualPayload, out_dir: Path) -> tuple[Path, Path]:
    """Genera el esquema visual del diseño metodológico (y tabla experimental si aplica)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "diseno-metodologico.svg"
    png_path = out_dir / "diseno-metodologico.png"

    width = 920
    cards = [
        ("NIVEL DE INVESTIGACIÓN", payload.nivel),
        ("DISEÑO Y MODALIDAD", f"{payload.diseno} — {payload.modalidad}".strip(" —")),
        ("POBLACIÓN Y MUESTRA", payload.poblacion_muestra or "Definida en el marco metodológico"),
        (
            "TÉCNICAS E INSTRUMENTOS",
            " | ".join(payload.tecnicas_instrumentos) if payload.tecnicas_instrumentos else "Según matriz Cap. 6",
        ),
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="520" viewBox="0 0 {width} 520">',
        "<defs>",
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#5A7184" />',
        "</marker>",
        "</defs>",
    ]

    cur_y = 65.0
    card_w = 840.0
    card_x = 40.0
    box_positions: list[tuple[float, float]] = []

    body_parts: list[str] = []
    for title, text in cards:
        lines = [title] + _wrap_lines(text, 88)
        h = max(56.0, len(lines) * 17 + 20)
        _draw_box(
            body_parts,
            card_x,
            cur_y,
            card_w,
            h,
            lines,
            fill="#E8EEF5",
            stroke="#1B365D",
            text_color="#10243E",
            bold_first=True,
        )
        box_positions.append((cur_y, h))
        cur_y += h + 22

    for i in range(len(box_positions) - 1):
        y1 = box_positions[i][0] + box_positions[i][1]
        y2 = box_positions[i + 1][0]
        cx = width / 2
        body_parts.append(
            f'<line x1="{cx}" y1="{y1}" x2="{cx}" y2="{y2}" stroke="#5A7184" stroke-width="1.8" marker-end="url(#arrow)" />'
        )

    if payload.grupos_experimentales:
        cur_y += 8
        body_parts.append(
            f'<text x="{card_x}" y="{cur_y}" font-family="Liberation Sans, Arial, sans-serif" '
            f'font-size="13" font-weight="bold" fill="#1B365D">Nomenclatura Experimental (Fidias Arias, pp. 35–36)</text>'
        )
        cur_y += 14
        col_widths = [280, 180, 200, 180]
        headers = ["Grupo", "Pretest", "Tratamiento", "Postest"]
        x_acc = card_x
        for hw, htext in zip(col_widths, headers):
            body_parts.append(
                f'<rect x="{x_acc}" y="{cur_y}" width="{hw}" height="28" fill="#1B365D" stroke="#FFFFFF" />'
            )
            body_parts.append(
                f'<text x="{x_acc + hw / 2}" y="{cur_y + 18}" text-anchor="middle" '
                f'font-family="Liberation Sans, Arial, sans-serif" font-size="12" font-weight="bold" fill="#FFFFFF">{htext}</text>'
            )
            x_acc += hw
        cur_y += 28
        for idx, g in enumerate(payload.grupos_experimentales):
            row_fill = "#F8FAFC" if idx % 2 == 0 else "#E8EEF5"
            vals = [g.etiqueta, g.pretest, g.tratamiento, g.postest]
            x_acc = card_x
            for hw, val in zip(col_widths, vals):
                body_parts.append(
                    f'<rect x="{x_acc}" y="{cur_y}" width="{hw}" height="28" fill="{row_fill}" stroke="#CBD5E1" />'
                )
                body_parts.append(
                    f'<text x="{x_acc + hw / 2}" y="{cur_y + 18}" text-anchor="middle" '
                    f'font-family="Liberation Sans, Arial, sans-serif" font-size="12" fill="#10243E">{html.escape(val)}</text>'
                )
                x_acc += hw
            cur_y += 28

    total_h = cur_y + 24
    parts[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{total_h:.0f}" viewBox="0 0 {width} {total_h:.0f}">'
    parts.append(f'<rect width="{width}" height="{total_h:.0f}" fill="#FFFFFF" />')
    parts.append(
        f'<text x="{width / 2}" y="38" text-anchor="middle" font-family="Liberation Sans, Arial, sans-serif" '
        f'font-size="18" font-weight="bold" fill="#1B365D">{html.escape(payload.titulo_proyecto)}</text>'
    )
    parts.extend(body_parts)
    parts.append("</svg>")

    svg_path.write_text("\n".join(parts), encoding="utf-8")
    _svg_to_png(svg_path, png_path)
    return svg_path, png_path


def render_gantt_svg(payload: CronogramaPayload, out_dir: Path) -> tuple[Path, Path]:
    """Genera el Diagrama de Gantt institucional (estilo cuadro p. 112) en SVG y PNG."""
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "cronograma-gantt.svg"
    png_path = out_dir / "cronograma-gantt.png"

    act_col_w = 340
    mes_col_w = 78
    n_meses = max(1, len(payload.meses))
    width = act_col_w + n_meses * mes_col_w + 48
    row_h = 30
    top_y = 60
    height = top_y + (len(payload.actividades) + 1) * row_h + 24

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" fill="#FFFFFF" />',
        f'<text x="{width / 2}" y="34" text-anchor="middle" font-family="Liberation Sans, Arial, sans-serif" '
        f'font-size="17" font-weight="bold" fill="#1B365D">{html.escape(payload.titulo)}</text>',
        f'<rect x="24" y="{top_y}" width="{act_col_w}" height="{row_h}" fill="#1B365D" stroke="#FFFFFF" />',
        f'<text x="34" y="{top_y + 20}" font-family="Liberation Sans, Arial, sans-serif" font-size="12" font-weight="bold" fill="#FFFFFF">ACTIVIDAD</text>',
    ]

    for idx, mes in enumerate(payload.meses):
        mx = 24 + act_col_w + idx * mes_col_w
        parts.append(f'<rect x="{mx}" y="{top_y}" width="{mes_col_w}" height="{row_h}" fill="#1B365D" stroke="#FFFFFF" />')
        parts.append(
            f'<text x="{mx + mes_col_w / 2}" y="{top_y + 20}" text-anchor="middle" '
            f'font-family="Liberation Sans, Arial, sans-serif" font-size="12" font-weight="bold" fill="#FFFFFF">{html.escape(mes)}</text>'
        )

    for r_idx, act in enumerate(payload.actividades):
        ry = top_y + (r_idx + 1) * row_h
        bg = "#F8FAFC" if r_idx % 2 == 0 else "#FFFFFF"
        parts.append(f'<rect x="24" y="{ry}" width="{act_col_w}" height="{row_h}" fill="{bg}" stroke="#CBD5E1" />')
        parts.append(
            f'<text x="34" y="{ry + 20}" font-family="Liberation Sans, Arial, sans-serif" font-size="11" fill="#10243E">{html.escape(act.actividad[:46])}</text>'
        )
        for m_idx in range(1, n_meses + 1):
            mx = 24 + act_col_w + (m_idx - 1) * mes_col_w
            active = act.inicio_mes <= m_idx <= act.fin_mes
            cell_fill = "#2B547E" if active else bg
            parts.append(f'<rect x="{mx}" y="{ry}" width="{mes_col_w}" height="{row_h}" fill="{cell_fill}" stroke="#CBD5E1" />')

    parts.append("</svg>")
    svg_path.write_text("\n".join(parts), encoding="utf-8")
    _svg_to_png(svg_path, png_path)
    return svg_path, png_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generador de esquemas visuales Fidias Arias.")
    parser.add_argument("--input", type=Path, help="JSON de variables para esquema de operacionalización.")
    parser.add_argument("--design", type=Path, help="JSON del diseño metodológico.")
    parser.add_argument("--gantt", type=Path, help="JSON de cronograma de actividades.")
    parser.add_argument("--output-dir", type=Path, default=Path("investigacion/esquemas"))
    args = parser.parse_args(argv)

    if not any([args.input, args.design, args.gantt]):
        parser.error("Debes especificar al menos --input, --design o --gantt.")

    if args.input:
        payload = VariablesPayload.model_validate(json.loads(args.input.read_text(encoding="utf-8")))
        svg_p, png_p = render_operacionalizacion_svg(payload, args.output_dir)
        print(f"Esquema de operacionalización generado: {svg_p} | {png_p}")

    if args.design:
        payload_d = DisenoVisualPayload.model_validate(json.loads(args.design.read_text(encoding="utf-8")))
        svg_p, png_p = render_diseno_svg(payload_d, args.output_dir)
        print(f"Esquema de diseño generado: {svg_p} | {png_p}")

    if args.gantt:
        payload_g = CronogramaPayload.model_validate(json.loads(args.gantt.read_text(encoding="utf-8")))
        svg_p, png_p = render_gantt_svg(payload_g, args.output_dir)
        print(f"Diagrama de Gantt generado: {svg_p} | {png_p}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
