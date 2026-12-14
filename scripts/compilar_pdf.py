"""Compilador institucional de Markdown metodológico a PDF (Fidias G. Arias, Cap. 10.4).

Normas aplicadas por defecto:
- Papel tamaño Carta (`us-letter`).
- Márgenes: superior 4 cm, izquierdo 4 cm, derecho 3 cm, inferior 3 cm (5 cm en inicio de capítulo).
- Tipografía Times New Roman (con fallback serif) a 12 pt e interlineado 1,5.
- Numeración de páginas en el extremo inferior derecho (omitida en portada).
- Citas en bloque, tablas académicas, figuras incrustadas y sangría francesa en Referencias.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import typst
import yaml


def _split_frontmatter(md_text: str) -> tuple[dict[str, str], str]:
    text = md_text.lstrip("\ufeff")
    if text.startswith("---\n") or text.startswith("---\r\n"):
        parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
        if len(parts) == 3:
            meta = yaml.safe_load(parts[1]) or {}
            clean_meta = {str(k): str(v) for k, v in meta.items() if v is not None}
            return clean_meta, parts[2].lstrip()
    return {}, text


def _escape_typst(text: str) -> str:
    """Escapa caracteres especiales de Typst preservando formato inline básico de Markdown."""
    placeholders: list[tuple[str, str]] = []

    def _stash(val: str) -> str:
        token = f"\x00PH{len(placeholders)}\x00"
        placeholders.append((token, val))
        return token

    text = re.sub(r"`([^`]+)`", lambda m: _stash(f"`{m.group(1)}`"), text)
    text = re.sub(r"\*\*([^*]+)\*\*", lambda m: f"\x00BS\x00{m.group(1)}\x00BE\x00", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", lambda m: f"\x00IS\x00{m.group(1)}\x00IE\x00", text)

    for ch in ("\\", "#", "$", "@", "<", ">", "[", "]", "~", "_"):
        text = text.replace(ch, "\\" + ch)

    text = text.replace("\x00BS\x00", "#strong[").replace("\x00BE\x00", "]")
    text = text.replace("\x00IS\x00", "#emph[").replace("\x00IE\x00", "]")
    for token, val in placeholders:
        text = text.replace(token, val)
    return text


def _convert_markdown_body(body: str, md_dir: Path, root_dir: Path) -> str:
    lines = body.splitlines()
    out: list[str] = []
    in_references = False
    i = 0

    def _resolve_img(raw_path: str) -> str:
        candidate = (md_dir / raw_path).resolve()
        if not candidate.exists():
            candidate = (root_dir / raw_path).resolve()
        try:
            rel = candidate.relative_to(root_dir.resolve())
            return "/" + rel.as_posix()
        except ValueError:
            return raw_path

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            out.append("")
            i += 1
            continue

        # Comentarios HTML <!-- ... --> o notas en *(...)*
        if stripped.startswith("<!--") and stripped.endswith("-->"):
            i += 1
            continue

        # Encabezados
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            level = len(m_h.group(1))
            title = m_h.group(2).strip()
            upper = title.upper()
            is_chapter = level == 1 and (
                upper.startswith("CAPÍTULO")
                or upper.startswith("CAPITULO")
                or upper in {"INTRODUCCIÓN", "INTRODUCCION", "REFERENCIAS", "REFERENCIAS BIBLIOGRÁFICAS", "ANEXOS", "APÉNDICES", "BIBLIOGRAFÍA PRELIMINAR"}
            )
            in_references = "REFERENCIAS" in upper or "BIBLIOGRAF" in upper
            if is_chapter:
                out.append("#pagebreak(weak: true)")
                out.append("#v(1cm)")
                out.append(f"= {_escape_typst(title)}")
            elif level == 1:
                out.append(f"= {_escape_typst(title)}")
            else:
                out.append(f"{'=' * level} {_escape_typst(title)}")
            i += 1
            continue

        # Imágenes ![alt](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if m_img:
            caption = m_img.group(1).strip()
            img_rel = _resolve_img(m_img.group(2).strip())
            if caption:
                out.append(
                    f'#figure(image("{img_rel}", width: 96%), caption: [{_escape_typst(caption)}])'
                )
            else:
                out.append(f'#align(center)[#image("{img_rel}", width: 96%)]')
            i += 1
            continue

        # Tablas Markdown
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                while len(row_cells) < len(header_cells):
                    row_cells.append("")
                rows.append(row_cells[: len(header_cells)])
                i += 1
            cols = ", ".join(["1fr"] * len(header_cells))
            out.append(f"#table(columns: ({cols}), align: left,")
            out.append('  fill: (x, y) => if y == 0 { rgb("#1B365D") } else if calc.even(y) { rgb("#F4F7FA") } else { white },')
            out.append('  stroke: 0.5pt + rgb("#CBD5E1"),')
            hdr_joined = ", ".join(f'[#text(fill: white, weight: "bold")[{_escape_typst(c)}]]' for c in header_cells)
            out.append(f"  table.header({hdr_joined}),")
            for row in rows:
                cells_joined = ", ".join(f"[{_escape_typst(c.replace('<br>', ' / '))}]" for c in row)
                out.append(f"  {cells_joined},")
            out.append(")")
            continue

        # Citas largas / blockquotes (> ...) — Cap. 10.2b: sangría y espacio sencillo
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            joined = " ".join(quote_lines)
            out.append(
                f"#block(inset: (left: 1.25cm, right: 1.25cm))[#set par(leading: 0.55em)\n{_escape_typst(joined)}]"
            )
            continue

        # Listas con viñetas o numeradas
        m_ul = re.match(r"^[-*]\s+(.*)$", stripped)
        if m_ul:
            out.append(f"- {_escape_typst(m_ul.group(1))}")
            i += 1
            continue

        m_ol = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m_ol:
            out.append(f"+ {_escape_typst(m_ol.group(2))}")
            i += 1
            continue

        # Párrafos regulares (con sangría francesa en sección de referencias)
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", ">", "|", "-", "*")) or re.match(r"^\d+\.\s+", nxt) or nxt.startswith("!["):
                break
            para_lines.append(nxt)
            i += 1
        para_text = " ".join(para_lines)
        if in_references:
            out.append(f"#block(below: 0.7em)[#par(hanging-indent: 0.8cm)[{_escape_typst(para_text)}]]")
        else:
            out.append(_escape_typst(para_text))

    return "\n".join(out)


def build_typst_document(md_text: str, md_dir: Path, root_dir: Path, modo: str) -> str:
    """Construye el fuente Typst completo conforme a Fidias Arias Cap. 10.4."""
    meta, body = _split_frontmatter(md_text)
    titulo = meta.get("titulo", "PROYECTO DE INVESTIGACIÓN")
    subtitulo = meta.get("subtitulo", "Anteproyecto de Investigación" if modo == "anteproyecto" else "Proyecto de Investigación")
    autor = meta.get("autor", "Investigador")
    tutor = meta.get("tutor", "")
    institucion = meta.get("institucion", "Institución Académica")
    lugar_fecha = meta.get("lugar_fecha", "")

    body_typ = _convert_markdown_body(body, md_dir, root_dir)

    portada = f"""#page(margin: (top: 4cm, bottom: 3cm, left: 4cm, right: 3cm), footer: none)[
  #set align(center)
  #set text(font: ("Times New Roman", "Liberation Serif", "DejaVu Serif"), size: 12pt)
  #strong[{_escape_typst(institucion.upper())}]
  #v(1fr)
  #text(size: 14pt, weight: "bold")[{_escape_typst(titulo.upper())}]
  #v(0.8cm)
  #emph[{_escape_typst(subtitulo)}]
  #v(1fr)
  #align(right)[
    #strong[Autor:] {_escape_typst(autor)}
    {f'\\ #strong[Tutor:] {_escape_typst(tutor)}' if tutor else ''}
  ]
  #v(1.2cm)
  {_escape_typst(lugar_fecha)}
]
"""

    indice = ""
    if modo == "proyecto":
        indice = """#pagebreak()
#outline(title: [ÍNDICE GENERAL], indent: 1.2em)
#pagebreak()
"""

    preamble = f"""#set page(
  paper: "us-letter",
  margin: (top: 4cm, bottom: 3cm, left: 4cm, right: 3cm),
  footer: context {{
    align(right)[#counter(page).display()]
  }},
)
#set text(font: ("Times New Roman", "Liberation Serif", "DejaVu Serif"), size: 12pt, lang: "es")
#set par(justify: true, leading: 0.78em, spacing: 1.15em)
#show table: set par(justify: false, leading: 0.55em)
#show table: set text(size: 10.5pt)
#show heading.where(level: 1): it => block(width: 100%, above: 1.1em, below: 0.8em)[#set text(size: 13pt, weight: "bold"); #align(center)[#it.body]]
#show heading.where(level: 2): it => block(above: 1em, below: 0.6em)[#set text(size: 12pt, weight: "bold"); #it.body]
#show heading.where(level: 3): it => block(above: 0.9em, below: 0.5em)[#set text(size: 12pt, weight: "bold", style: "italic"); #it.body]

{portada}
#counter(page).update(1)
{indice}
"""
    return preamble + "\n" + body_typ


def compile_markdown_to_pdf(
    input_md: Path,
    output_pdf: Path,
    *,
    modo: str = "anteproyecto",
    root_dir: Path | None = None,
) -> Path:
    """Compila un archivo Markdown metodológico a PDF institucional usando Typst."""
    root = (root_dir or Path.cwd()).resolve()
    md_path = input_md.resolve()
    md_text = md_path.read_text(encoding="utf-8")
    typst_source = build_typst_document(md_text, md_path.parent, root, modo=modo)

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    pdf_bytes = typst.compile(typst_source.encode("utf-8"), root=str(root), format="pdf")
    output_pdf.write_bytes(pdf_bytes)
    return output_pdf


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compila documentos Markdown de Fidias Arias a PDF institucional.")
    parser.add_argument("--input", type=Path, required=True, help="Archivo Markdown fuente.")
    parser.add_argument("--output", type=Path, required=True, help="Archivo PDF destino.")
    parser.add_argument("--modo", choices=["anteproyecto", "proyecto"], default="anteproyecto")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Raíz del repositorio para resolver imágenes.")
    args = parser.parse_args(argv)

    out = compile_markdown_to_pdf(args.input, args.output, modo=args.modo, root_dir=args.root)
    print(f"PDF institucional generado exitosamente: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
