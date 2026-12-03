# Guía del tablero Kanban — S14 · GORE Ayacucho

Modalidad: tablero utilizable en HTML local, acompañado de una tabla CSV transferible. No conecta con el MVP ni con Supabase. No sincroniza entre integrantes.

## Base conservada

**Product Goal:** Los residentes de obra del GORE Ayacucho comprenden de forma completa y autónoma qué deben corregir y qué sustento necesitan ante una observación de ampliación de plazo, con mejor desempeño que ante el formato continuo comparable y sin interpretaciones técnicamente perjudiciales.

**Sprint Goal de referencia:** El participante puede finalizar su ejercicio con certeza de que su respuesta quedó almacenada, y el evaluador puede recuperarla completa para realizar la revisión.

**Definition of Done:** El incremento estará terminado cuando el participante pueda registrar una respuesta y recibir confirmación verificable de su almacenamiento en Supabase; el evaluador pueda recuperarla completa, sin pérdida ni alteración de datos; y las pruebas funcionales, incluidos los escenarios de error, estén documentadas y superadas.

Se conserva la aceptación de HS01 por la tribu para avanzar. Este tablero no reabre esa decisión ni acredita HS02.

## A. Flujo propuesto

Estado por verificar (bandeja fuera del flujo) → Por hacer → En curso → En verificación → Terminado.

La información disponible en S13 presenta elementos candidatos. Se trasladan sin añadir alcance, dejando pendiente confirmar qué seleccionaron efectivamente los Developers. El estado real de todos es **No verificado**, no «No iniciado». Si la tribu confirma una selección distinta, se debe ajustar la estructura antes de usarla como Sprint Backlog definitivo.

El trabajo comienza al entrar en En curso y termina al entrar en Terminado. Por hacer es espera previa. Un bloqueo se marca dentro de la etapa actual. También cuenta como trabajo en curso si afecta una tarjeta en En curso o En verificación.

No se fija un límite WIP sin acuerdo. El campo opcional permite registrar un límite para En curso + En verificación. El tablero no estima capacidad, productividad ni fechas.

## B. Reglas de transición

| Estado | Entrada y salida |
| --- | --- |
| Estado por verificar | Sin evidencia suficiente de ejecución. Confirmar selección y estado real antes de clasificar. Puede ubicarse directamente en la etapa respaldada por evidencia al hacer el inventario inicial. |
| Por hacer | Selección confirmada y trabajo declarado no iniciado. Para iniciar, registrar responsable, evidencia del comienzo y condiciones externas comprobadas; dependencias terminadas. |
| En curso | Trabajo efectivamente iniciado. Pasar a verificación cuando se hayan realizado las tareas. |
| En verificación | Revisar criterios y pruebas. Un fallo devuelve la tarjeta a En curso con motivo y evidencia; no se abre automáticamente otra tarjeta. |
| Terminado | Criterios marcados como comprobados, evidencia, revisor y ausencia de bloqueo. Puede reabrirse si aparece evidencia que invalida el cierre; el historial permanece. |

Toda actualización exige un motivo. Los movimientos registran declaraciones de la tribu: el HTML no evalúa si una bitácora es auténtica ni comprueba Supabase. Las fechas del historial indican cuándo se registró una declaración, no cuándo ocurrió necesariamente el trabajo.

La retirada posterior de un criterio o dependencia requiere revisar las tarjetas afectadas; el tablero no propaga automáticamente estados ni convierte el Sprint completo en terminado.

## C. Tarjetas y jerarquía

Los PB01, PB02, PB03, PB04 y PB05 son elementos de origen del Product Backlog. Las seis tarjetas son divisiones de ejecución ya contempladas en S13. Sus tareas se mantienen como listas internas, evitando contar un PBI y sus tareas como entregas diferentes.

El bloque PB01.2 / PB03.1 se separó conforme a la división ya planteada en S13: errores/reintentos y recarga/conservación. No añade requisitos.

| ID | Descripción | Origen | Tipo | Estado verificado | Dependencia | Criterios resumidos | Observaciones |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PB02.1 | Verificar accesos | PB02 | Verificación / RNF | No verificado | Entorno y cuentas autorizadas | Crear y recuperar según rol; rechazar accesos indebidos. | No es auditoría integral. |
| PB01.1 | Almacenar respuesta | PB01 | Verificación existente | No verificado | PB02.1 | Persistencia íntegra e identificador verificable. | Avanzar de pantalla no demuestra guardado. |
| PB05.1 | Recuperar respuesta | PB05 | Trazabilidad | No verificado | PB01.1 | Caso y participante correctos; contenido íntegro; evaluar no altera la respuesta. | Reutiliza panel existente. |
| PB04.1 | Confirmar cierre | PB04 | Mejora existente | No verificado | PB01.1 y PB05.1 | Mensaje y estado coinciden con guardado; no implican aprobación SGD. | Ajustes acotados. |
| PB01.2 | Errores y reintentos | PB01 | Pruebas | No verificado | PB01.1 y PB04.1 | Rechazo claro; sin éxito falso ni duplicaciones; pruebas documentadas. | Fallos posibles, no confirmados. |
| PB03.1 | Recarga y conservación | PB03 | Incidencia reportada | No verificado | PB01.1 y PB04.1 | Registro guardado recuperable; límites del borrador comprobados; regresión de correcciones. | Reporte RO01; causa pendiente. |

El CSV y las tarjetas del HTML contienen los criterios completos. Cada tarjeta muestra ID, título, origen, tipo, estado, selección, responsable, dependencias, tareas, criterios, fuente, evidencia, revisor, bloqueo e historial. No se han asignado responsables o fechas.

## D. Cómo abrir y utilizar

1. Descargar `Tablero_Kanban_GORE_S14.html` y abrirlo con Chrome o Edge. No requiere instalar paquetes ni conexión para utilizar el tablero.
2. Leer los objetivos y políticas. La tribu revisa el flujo; después registrar su acuerdo en «Registrar acuerdos». No es aprobación automática.
3. Abrir cada tarjeta, confirmar si los Developers la seleccionaron y declarar el estado realmente comprobado. Mantener No verificado cuando falten datos.
4. Registrar responsable solo cuando exista una asignación real. Confirmar condiciones externas únicamente después de verificarlas.
5. Actualizar tareas, criterios y evidencias a medida que el trabajo ocurra. Registrar motivo; evitar datos personales y credenciales.
6. Marcar bloqueo solo con un impedimento observado y motivo concreto. Las dependencias conocidas no son por sí solas bloqueos confirmados.
7. Antes de terminar, comprobar criterios, registrar evidencia y revisor, y resolver el bloqueo. El cumplimiento integrado de la DoD se revisa por separado al cerrar el Increment.
8. Descargar JSON al terminar la sesión de coordinación. El HTML original no incorpora automáticamente las modificaciones.

### Conservación y colaboración

- Los cambios se guardan mediante almacenamiento local del navegador. Si falla o está deshabilitado, aparece una advertencia y los datos solo quedan en la pestaña.
- El JSON es el respaldo editable: permite trasladar el estado a otra computadora. La importación reemplaza la copia local, previa confirmación; no combina historiales de dos integrantes.
- El CSV sirve para trasladar la tabla a una hoja de cálculo u otra herramienta. No conserva toda la configuración e historial del JSON.
- Para evitar versiones contradictorias, acordar una persona custodio de la copia maestra; no se asigna de oficio. Coordinar actualizaciones secuenciales. No existe coedición automática.
- No se adjuntan archivos al tablero. El campo evidencia guarda referencias y notas; los archivos originales deben conservarse en la ubicación acordada por la tribu.

## E. Datos pendientes

Selección definitiva del Sprint; ejecución real; acuerdo del flujo; responsables; fechas reales; límite WIP si se adopta; accesos al entorno; evidencias de QA; custodio del respaldo y ubicación autorizada de evidencias.

Ningún bloqueo está declarado inicialmente. Esto significa «no reportado», no que se haya comprobado ausencia de impedimentos.

## F. Comprobaciones del tablero

Se ejecutaron 15 grupos de pruebas automatizadas de DOM con jsdom: estado inicial, acuerdos, selección, dependencias, inicio, paso por revisión, bloqueos, tareas, criterios de cierre, WIP, almacenamiento, validación de respaldo, búsqueda, exportaciones y ausencia de errores JavaScript.

El diálogo y la descarga se interceptaron en el entorno de pruebas. No se realizó una comprobación visual en navegador ni una descarga física desde Chrome/Edge. Los registros ficticios de QA no se incluyeron en la entrega.

Estas pruebas corresponden exclusivamente al tablero. No prueban guardado del MVP, permisos de Supabase, ejecución del Sprint ni validación con usuarios.
