"""Workflow dinámico: Búsqueda y recopilación bilingüe de fuentes (ES / EN).

Ejecutar con `run_workflow(ScriptPath=".../workflows/wf_busqueda_fuentes_bilingue.py", Args={"tema": "...", "variables": ["..."]})`.
"""

tema = args.get("tema", "")
variables = args.get("variables", [])
if not tema:
    raise ValueError("Debes pasar 'tema' en Args para iniciar la búsqueda bilingüe.")

phase("Búsqueda paralela en Español e Inglés")
ejes = [
    {
        "idioma": "español",
        "instruccion": (
            f"Busca fuentes académicas verificables en español sobre: {tema}. "
            f"Variables clave: {', '.join(variables) if variables else 'según brief'}. "
            "Clasifica fuentes primarias/secundarias y guarda fichas en investigacion/01-fuentes/."
        ),
    },
    {
        "idioma": "inglés",
        "instruccion": (
            f"Search verifiable peer-reviewed academic sources in English related to: {tema}. "
            f"Key variables: {', '.join(variables) if variables else 'from brief'}. "
            "Write analytical summary cards in Spanish inside investigacion/01-fuentes/ preserving original APA-UPEL citations and verified URLs/DOIs."
        ),
    },
]

resultados = await parallel(
    ejes,
    lambda eje: agent(
        f"Eje de búsqueda ({eje['idioma']}): {eje['instruccion']}",
        schema={"type": "string"},
        role=f"Búsqueda fuentes ({eje['idioma']})",
        type_name="agente-busqueda-fuentes",
    ),
)

phase("Consolidación bibliográfica APA-UPEL")
resumen = await agent(
    "Consolida las fichas generadas en investigacion/01-fuentes/, elimina duplicados, "
    "ordena alfabéticamente las referencias en investigacion/01-fuentes/bibliografia-apa-upel.md "
    f"y reporta brechas pendientes.\n\nResumen ES:\n{resultados[0]}\n\nResumen EN:\n{resultados[1]}",
    schema={"type": "string"},
    role="Consolidación APA-UPEL",
    type_name="agente-busqueda-fuentes",
)

log(resumen)
