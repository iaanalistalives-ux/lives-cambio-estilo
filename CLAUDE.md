# CLAUDE.md — Cambio de estilo y liberación (lives-cambio-estilo)

Las reglas generales de trabajo están en el repo privado `lives-instrucciones` (CLAUDE.md). Este archivo solo describe esta herramienta.

## Qué hace
Dos apps de Costura de la especificación de Ingeniería («Especificación para Sistemas – Apps de cambio de estilo y liberación», copia en `AD\nuevos\Costura\Cambio_de_estilo`), en una sola pantalla `index.html` con menú de tarjetas y la pastilla «← Menú» abajo a la izquierda. Va al portal. Reemplaza a Botones de la línea de costura (`lives-andon-costura`) en el cambio de estilo; Andon no se tocó.
- **Liberación de estilos** (`?vista=lib`): semana ‹ › y tarjetas por estilo programado (verde LIBERADO ✓ con 8/8, rojo NO LIBERADO n/8). Al tocar: checklist de las 8 áreas con plazo (D = día de inicio de graduación + 1; PCP D-14, Desarrollo D-7, Lavandería D-6, Corte D-4, Almacén, Avíos, Ingeniería y Mecánica D-3), casilla que marca la entrega con la fecha de hoy, fecha corregible, estados A TIEMPO / +N DÍAS / PENDIENTE / +N DÍAS · No entrega y, con 8/8, el cumplimiento (100 CUMPLE, 75–99 REGULAR, <75 NO CUMPLE) con «Se demoró:». «+ Programar estilo» (Ingeniería) elige el estilo de los del programa de PCP de la planta, la línea y la fecha de graduación.
- **Cambio de estilo** (`?vista=cam`; tablet de planta con `?linea=4`): elegir línea (queda en el equipo), mecánicos de apoyo y un estilo liberado de la semana → «Iniciar cambio de estilo». Luego una tarjeta por máquina del balance, por sección, con su estado y reloj: Por graduar → GRADUANDO → POR REVISAR (retazo: aprobar o REGRADUAR) → EN PRUEBA (espera de maquinista, prueba, revisión en prenda: OK / Calidad / Regraduar) → CON CALIDAD → ✓ LISTO. Parada con motivo y Reanudar. Con todas listas: 1.ª prenda (iniciar, pasa a Calidad, rechazo/corrección, aprobar). «FIN DE LA GRADUACIÓN DEL ESTILO» guarda y muestra el resumen (cumplimiento = objetivo ÷ tiempo real; tiempo por etapa; máquinas por mecánico; operación más difícil). Se pone al día sola cada 15 s.
- **Historial de cambios** (`?vista=his`): filtros fecha, línea, estilo, mecánico; KPIs (cumplimiento Σ objetivo ÷ Σ real, cambios a tiempo, cambios, minutos en paradas); ¿Dónde se demora?, Pareto de incidencias (80 %), mecánicos, 4 máquinas que más cuesta graduar y la tabla de cambios con su resumen (regla 500). «Descargar Excel» LIVES (`window.LS_XLS`).
- **Balance y tiempos** (`?vista=bal`): «Subir balance» lee en el navegador el reporte del sistema «Balance de Operaciones del Tarifado de Costura» (`RptBalancev21.xlsx`, un estilo por archivo): estilo, versión, status y fecha del título; operaciones por sección; cantidad de máquinas = diferencia del «#Maq real» acumulado por código; solo deja guardar si cuadra con el cuadro resumen T. MAQ / OPE / #Maq real. Excepción temporal a «nadie sube archivos» (decisión de Christian, 21/12/2026) hasta que Sistemas conecte el balance directo. Ahí mismo Ingeniería edita los minutos por grupo (Recta 14, Remalle 17, Recubierto 20) y el grupo de cada código de máquina.
- Objetivo (fórmula de Ingeniería) = (14 × rectas + 17 × remalles + 20 × recubiertos) ÷ mecánicos + 15 min de 1.ª prenda. Si una máquina del balance no tiene grupo, el objetivo no se calcula.
- Tiempos en minutos de reloj sin el almuerzo de la línea (L2 y L4 11:00–11:45, L6 11:45–12:30); las paradas se descuentan del tiempo de su etapa.

## Base de datos (Supabase lives-datos) — prefijo `cest_`
Registro `AD\entregables\SQL_registro\Ce01 cambio de estilo base.sql` (migraciones ce01_*).
- Catálogos: `cest_parametros` (REGISTRO_LIBRE, MIN_PRIMERA_PRENDA, colores de cumplimiento), `cest_categorias` (grupos y minutos), `cest_tipos_maquina` (códigos del balance), `cest_personas` (mecánicos, supervisores, responsables; los «por confirmar» llevan código `CEP-`), `cest_lineas` (línea por código de `cat_lineas`: L2 = LIN-0001, L4 = LIN-0003, L6 = LIN-0005), `cest_areas`, `cest_motivos`.
- Registros: `cest_balances` + `cest_balance_ops`, `cest_programa`, `cest_entregas`, `cest_cambios`, `cest_cambio_mecanicos`, `cest_maquinas`, `cest_tiempos`, `cest_paradas`, `cest_primera_prenda`, `cest_pp_tiempos`. Nada se borra: se anula.
- Vistas: `publico_cest_programa`, `publico_cest_cambios`.
- Puerta única `cest_api(p_accion, p)`; lectura: inicio, semana, checklist, estilos, balances, balance, linea, cambio, resumen, historial; escritura: categoria_guardar, tipo_guardar, subir_balance, anular_balance, programar, programa_editar, programa_anular, entrega_marcar, entrega_quitar, cambio_iniciar, cambio_apoyos, maquina, primera_prenda, cambio_fin, cambio_anular.
- Lee de otras herramientas: `programas_filas` (programa de PCP tipo DESTINO, taller LIVES) y `cat_lineas`. No usa Storage.

## Quién puede registrar
Libre durante las pruebas (`cest_parametros.REGISTRO_LIBRE` = SI). Christian y sistemas siempre; Rodrigo (rcamogliano) solo ve. Se firma con `?usuario=` o con «Identificarme» fuera del portal. A Sistemas: `cest_puede` es la pieza que reemplazan con su seguridad.

## Botones por persona
`window.LS_BOT` con CEST-LIB, CEST-CAM, CEST-HIS, CEST-BAL (tarjetas), CEST-PRG, CEST-ENT, CEST-INI, CEST-FIN, CEST-ANU, CEST-SUB, CEST-XLS (registro BT30). Con el link de planta (`?linea=`) no se aplica, igual que Botones de la línea, para no bloquear la tablet.

## Por confirmar (datos)
Grupo de COL2 y REC2; días calendario o hábiles en los plazos; jornada por línea; nombres completos y usuarios de mecánicos, supervisores y Calidad; si PCP marca su entrega o sale sola del programa; responsable de Desarrollo; qué hace Andon en producción.
