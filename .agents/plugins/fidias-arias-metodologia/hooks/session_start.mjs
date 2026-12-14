import fs from 'node:fs';
import path from 'node:path';

function main() {
  let payload = {};
  try {
    const raw = fs.readFileSync(0, 'utf8');
    if (raw.trim()) {
      payload = JSON.parse(raw);
    }
  } catch {
    payload = {};
  }

  const cwd = payload.cwd || (Array.isArray(payload.workspacePaths) && payload.workspacePaths[0]) || process.cwd();
  const briefPath = path.join(cwd, 'investigacion', '00-gestion', 'brief-investigador.json');

  const pyCmd = process.platform === 'win32'
    ? '.venv\\Scripts\\python.exe scripts\\brief_investigador.py'
    : '.venv/bin/python scripts/brief_investigador.py';

  let message = '';
  if (!fs.existsSync(briefPath)) {
    message = [
      '[PROTOCOLO INICIAL FIDIAS ARIAS - BRIEF DEL INVESTIGADOR REQUERIDO]',
      'No se encontró investigacion/00-gestion/brief-investigador.json.',
      'Si el usuario inicia o plantea un diseño de investigación en este turno:',
      '1. Activa inmediatamente la skill `fidias-brief-epistemologico` antes de definir objetivos, marco teórico o diseño.',
      `2. Lanza el Brief para el Investigador formulando preguntas diagnósticas interactivas (usando \`ask_question\` en la interfaz o guiando hacia \`uv run fidias-brief\` / \`${pyCmd}\` en terminal) para verificar si el problema pertenece al verdadero conocimiento científico o si es idílico/imposible/meramente práctico (Caps. 1, 2.1, 3.1.2 y 7.1).`,
      '3. Persiste el dictamen en `investigacion/00-gestion/brief-investigador.json` y `brief-investigador.md`.'
    ].join('\n');
  } else {
    try {
      const data = JSON.parse(fs.readFileSync(briefPath, 'utf8'));
      const tema = data.tema_delimitado || data.tema_especifico || 'Sin tema delimitado';
      const veredicto = data.veredicto || 'PENDIENTE';
      message = [
        `[ESTADO DEL PROYECTO FIDIAS ARIAS]`,
        `Tema delimitado: ${tema}`,
        `Dictamen epistemológico del Brief: ${veredicto}`,
        veredicto === 'VIABLE'
          ? 'El Brief ya fue validado. Puedes continuar con búsqueda de fuentes (`agente-busqueda-fuentes`), operacionalización (`fidias-operacionalizacion-variables`), diseño (`agente-diseno-metodologico`) o redacción del anteproyecto (`agente-redactor-anteproyecto`).'
          : 'El Brief aún no tiene dictamen VIABLE. Revisa o reformula el problema con `fidias-brief-epistemologico` antes de avanzar al diseño.'
      ].join('\n');
    } catch {
      message = '[PROTOCOLO INICIAL FIDIAS ARIAS] Existe `brief-investigador.json` pero no es JSON válido. Ejecuta `fidias-brief-epistemologico` para regenerarlo.';
    }
  }

  process.stdout.write(JSON.stringify({
    injectSteps: [
      {
        systemMessage: {
          systemMessage: message
        }
      }
    ]
  }));
}

main();
