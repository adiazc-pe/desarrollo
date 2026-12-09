# E4 Tribu 2 - Métricas Kanban de Trello desde GitHub Actions

Ejecuta las métricas Kanban en GitHub, bajo demanda, **sin insertar claves en el archivo Python**.

## Archivos

- `Calcular_Metricas_Trello_E4_Completo.py` (en la raíz del repositorio).
- `.github/workflows/metricas-trello-e4.yml` (ruta exacta, incluyendo carpetas ocultas).

## Preparación

1. Sube ambos archivos al repositorio, respetando la estructura.
2. En GitHub: `Settings > Secrets and variables > Actions > New repository secret`.
3. Agrega dos secretos con los nombres **exactos**:
   - `TRELLO_API_KEY` = tu API Key real.
   - `TRELLO_TOKEN` = tu Token real.
4. El ID `GzgWdXD1` aparece en YAML y Python como valor por defecto. Cámbialo si tu tablero cambia.
5. Ve a `Actions > Metricas Kanban E4 - Trello > Run workflow`.
6. Elige `desde` y `hasta` (formato AAAA-MM-DD), y selecciona `Run workflow`.
7. Abre la ejecución finalizada y, al pie de la página, descarga el artefacto `Reportes-Metricas-Kanban-E4`.

El artefacto contiene `01_Resumen_Metricas_E4.csv`, `02_Detalle_Tarjetas_E4.csv` y `03_Reporte_Metricas_E4.json`.

## Seguridad y límites

- No subas al repositorio un script anterior con las credenciales reales incrustadas.
- Para datos de proyectos y evaluaciones, utiliza un repositorio privado y controla quién accede a los artefactos.
- El programa solo consulta la API de Trello; no modifica tarjetas.
- WIP y Work Item Age son una fotografía a la hora de ejecución. Throughput y Cycle Time utilizan el periodo seleccionado y el historial disponible.
- Si aún no hay movimientos de inicio o fin, algunas métricas aparecerán como no calculables; **no representa un error de Actions**.
- Este flujo no es una página pública ni un tablero en vivo; es un reporte descargable por ejecución.
