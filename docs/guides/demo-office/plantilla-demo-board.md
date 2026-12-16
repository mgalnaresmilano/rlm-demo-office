# Demo board · <Cliente>

> Plantilla. `director-demo` la copia a `CLIENTE/oficina/demo-board.md`, fuera de cualquier
> repositorio, y es el único que escribe en la copia. Reglas en el
> [protocolo](protocolo.md).

## Ficha

| Campo | Valor |
|---|---|
| Cliente | |
| Nombre corto `<c>` | minúsculas, sin espacios ni tildes, p. ej. `abc-distribucion` |
| Fecha y duración de la demo | |
| Audiencia e idioma | |
| `REPO` (ruta y remoto) | |
| Visibilidad de `REPO` | privado / público / local (sin remoto: privado hasta que se añada uno) / desconocido · comprobado con `gh repo view --json visibility` el <fecha> |
| Estructura de `REPO` | clon completo de `rlm-base-dev` / proyecto ligero |
| Org destino | alias `sf`: · alias `cci`: · tipo (TSO, scratch, sandbox) |
| Prefijo de metadata | p. ej. `ABC_` |
| Marcador de registros creados en la demo | p. ej. `[Demo ABC]` en `Description`; el reinicio los borra |
| Marcador de semillas | p. ej. `[Semilla ABC]`; el reinicio los conserva |

## Brief

Resumen del encargo del usuario: objetivo de la demo, casos de uso pedidos, restricciones.

## Rutas por agente

Rellena la columna que corresponda a la estructura de `REPO` y borra la otra. Cada ruta tiene un
solo dueño; lo que no aparece aquí no lo escribe nadie sin pasar por el director.

| Agente | Clon completo de `rlm-base-dev` | Proyecto ligero |
|---|---|---|
| `director-demo` | `CLIENTE/oficina/demo-board.md`, `CLIENTE/oficina/discovery-<c>.md`, bandeja de lecciones | igual |
| `investigador-cliente` | nada (solo lectura) | igual |
| `arquitecto-rlm` | `CLIENTE/oficina/plan-<c>.md` | igual |
| `constructor-datos` | `datasets/sfdmu/<c>/`, `scripts/<c>/datos/`, `scripts/apex/<c>/semillas/` | `data/sfdmu/`, `scripts/datos/`, `scripts/apex/semillas/` |
| `constructor-metadata` | `unpackaged/post_<c>/` (salvo `aiAuthoringBundles/`), `scripts/<c>/metadata/`, su entrada en `sfdx-project.json` | `force-app/` (salvo `aiAuthoringBundles/`), `org-config/`, `scripts/metadata/` y los ficheros raíz (`sfdx-project.json`, `.forceignore`, `.gitignore`, `README.md`) |
| `agentforce-builder` | `unpackaged/post_<c>/aiAuthoringBundles/` | `force-app/main/default/aiAuthoringBundles/` |
| `guionista` | `CLIENTE/oficina/guion/` | igual |
| `ensayador` | `scripts/<c>/ensayo/`, `CLIENTE/oficina/ensayos/` | `scripts/ensayo/`, `CLIENTE/oficina/ensayos/` |

## Fases

Las olas marcan qué va en paralelo. Ajusta la lista al plan del arquitecto.

| Fase | Ola | Objetivo | Agente | Depende de | Aceptación | Estado |
|---|---|---|---|---|---|---|
| F0 Arranque | 0 | Board, `REPO`, org y visibilidad confirmados | director-demo | | Ficha completa | |
| F1 Discovery | 1 | Negocio, pricing, glosario, interlocutores | investigador-cliente | F0 | Discovery con fuentes | |
| F2 Plan | 1 | Casos de uso → capacidades, escenas, reparto | arquitecto-rlm | F0 (F1 para la versión final) | Plan aprobado por el usuario | |
| F3 Modelo de datos | 2 | Objetos, campos, permisos | constructor-metadata | F2 | Despliegue verde | |
| F4 Catálogo y precios | 2 | Productos, listas, procedimientos | constructor-datos | F3 | Carga idempotente y precio de muestra correcto | |
| F5 Reglas | 2 | Decision tables, expression sets, CML | constructor-metadata (definiciones) y constructor-datos (filas) | F3, F4 | Tablas *Fresh*, regla probada | |
| F6 Procesos | 2 | Aprobaciones, documentos, contratos | constructor-metadata | F3 | Flujo probado por script | |
| F7 Interfaz | 2 | LWC, páginas, app | constructor-metadata | F3 | Jest verde, páginas asignadas | |
| F8 Agentes | 2 | Agentes de Agentforce | agentforce-builder | F3 | Preview correcto | |
| F9 Datos de demo | 2 | Cuentas, oportunidades, semillas | constructor-datos | F3, F4 | Recuentos esperados | |
| F10 Reinicio | 2 | Volver al estado inicial con un clic o un script | constructor-metadata (construye); ensayador (verifica) | F9 | Comprobaciones en verde | |
| F11 Guion | 2 | Guion, chuleta, versión corta, resumen comercial | guionista | F2 listo para aprobar (borrador), F12 (final) | Cifras del guion = org | |
| F12 Ensayo | 3 | Ensayo completo sin interfaz | ensayador | F3-F10 | Todas las escenas OK | |

## Tareas en curso

| Id | Fase | Agente | Encargo | Saltos | Estado | Resultado |
|---|---|---|---|---|---|---|
| T1 | | | | 0 | | |

## Necesita decisión

| Id | Fecha | Pregunta | Opciones | Recomendación | ¿Bloquea? | Respuesta |
|---|---|---|---|---|---|---|

## Decisiones tomadas

| Fecha | Decisión | Quién | Motivo |
|---|---|---|---|

## Riesgos y bloqueos

-

## Registro

- <fecha hora> · <evento>
