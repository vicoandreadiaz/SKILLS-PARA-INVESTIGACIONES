---
name: fidias-anteproyecto-y-formato-pdf
description: >-
  Redacta y estructura el Anteproyecto (Cap. 8.3) o Proyecto de Investigación completo (Cap. 8.5 p. 99) bajo normas APA-UPEL y estilo impersonal en futuro (Cap. 10), compila el entregable institucional en PDF y ejecuta la Autoevaluación de 10 puntos (Apéndice p. 143).
---

# Anteproyecto, Proyecto Completo, Normas APA-UPEL y Compilación PDF

Usa esta skill (y delega la redacción al subagente `agente-redactor-anteproyecto`) cuando el Brief, las fuentes, la operacionalización y el diseño metodológico estén listos para generar los entregables formales.

## 1. Modalidades de Entregable
- **Anteproyecto de Investigación (`investigacion/02-anteproyecto/anteproyecto.md` → `.pdf`):** Documento breve (~8 páginas a 1,5 líneas; Cap. 8.3, p. 95) usando `plantillas/anteproyecto-base.md`.
- **Proyecto de Investigación Completo (`investigacion/03-proyecto/proyecto.md` → `.pdf`):** Esquema sugerido completo (Cap. 8.5, p. 99 y Cap. 9) usando `plantillas/proyecto-esquema-arias.md`, incluyendo Portada, Índice, Introducción, Caps. 1–4 (con Gantt de Aspectos Administrativos), Referencias y Anexos/Apéndices.

## 2. Reglas de Presentación y APA-UPEL (Cap. 10)
- **Redacción:** Modo **impersonal** y **tiempo futuro** (Cap. 10.4, p. 130).
- **Citas:** Directas ≤ 3 líneas (entre comillas dentro del texto), directas > 3 líneas (bloque aparte con sangría y sin comillas, indicando página), indirectas/paráfrasis/resumen (autor, año y página en paráfrasis/resumen según UPEL), cita de cita (`Ander-Egg (citado por Tamayo, 2001)`).
- **Referencias:** Solo obras citadas, orden alfabético, **sangría francesa**, reglas específicas para libros, artículos, tesis, leyes y fuentes electrónicas (`Consultado el día, mes y año en: URL` sin punto final en la URL).
- **Maquetación institucional PDF (Cap. 10.4, pp. 130–131):** Papel carta, Times New Roman 12 pt (o serif equivalente), márgenes 4 cm superior/izquierdo y 3 cm inferior/derecho (5 cm superior en página de inicio de capítulo), interlineado 1,5, numeración inferior derecha.

## 3. Compilación Automática a PDF y Autoevaluación
1. Compila el entregable institucional en PDF ejecutando:
   ```powershell
   .\.venv\Scripts\python.exe scripts\compilar_pdf.py --input investigacion\02-anteproyecto\anteproyecto.md --output investigacion\02-anteproyecto\anteproyecto.pdf --modo anteproyecto
   ```
   *(O con `--modo proyecto` para el proyecto completo).*
2. Verifica visualmente el PDF resultante y ejecuta la **Autoevaluación de Fidias Arias (10 ítems SI/NO)** definida en [autoevaluacion-arias.md](./references/autoevaluacion-arias.md), guardando el resultado en `investigacion/00-gestion/autoevaluacion.md`.
