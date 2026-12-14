"""Workflow dinámico: Auditoría paralela de coherencia metodológica y Autoevaluación (p. 143)."""

target_doc = args.get("documento", "investigacion/02-anteproyecto/anteproyecto.md")

ejes = [
    ("Coherencia Problema-Objetivos-Hipótesis", "Verifica Caps. 3.5 y 4.5 en matriz-consistencia.md y " + target_doc),
    ("Operacionalización y Correspondencia con Instrumentos", "Verifica Cap. 5 y 6.5.1 entre variables.json, esquemas/ y 04-instrumentos/"),
    ("Diseño, Muestra y Validez", "Verifica Cap. 2 y 7 en diseno-metodologico.md y " + target_doc),
    ("APA-UPEL, Estilo Futuro y Autoevaluación 10 puntos", "Verifica Cap. 10 y Apéndice p. 143 en " + target_doc + " y 01-fuentes/referencias.json"),
]

phase("Auditoría paralela por ejes")
hallazgos = await parallel(
    ejes,
    lambda eje: agent(
        f"Audita '{eje[0]}': {eje[1]}. Lista brechas concretas y correcciones requeridas.",
        schema={"type": "string"},
        role=eje[0],
        type_name="self",
    ),
)

phase("Dictamen consolidado")
for idx, (titulo, _) in enumerate(ejes):
    log(f"## {titulo}\n{hallazgos[idx]}\n")
