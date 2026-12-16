# Lecciones de la oficina de demos

Errores ya pagados en demos anteriores, para no repetirlos. Las leen todos los subagentes al
empezar ([protocolo](protocolo.md), sección 10). Este fichero es público: cada lección es genérica
y no lleva nombres, cifras ni documentos de ningún cliente.

Las lecciones nuevas entran primero en la bandeja privada (`~/.cursor/demo-office/lecciones-bandeja.md`)
y llegan aquí por pull request.

## Entorno y herramientas

- **`npx` falla si la ruta del proyecto contiene `:`.** Llama a Jest por su ruta completa:
  `node node_modules/@salesforce/sfdx-lwc-jest/bin/sfdx-lwc-jest`.
- **La política corporativa de Chrome puede bloquear DevTools** (*"DevTools remote debugging is
  disallowed by the system admin"*). Sin depuración remota no hay automatización de navegador:
  compruébalo antes de planificar un ensayo con Robot o Playwright, y prevé un ensayo sin
  interfaz.
- **Resume las salidas de despliegue y de tests.** Guarda `--json` en un fichero
  (`sf project deploy start ... --json 2>/dev/null > /tmp/dep.json`) y extrae solo los errores con
  un script, en vez de leer la salida completa.
- **SFDMU 5.6.4 o superior.** Las versiones 5.x anteriores duplican registros al repetir un Upsert
  con externalId por relación.

## Construcción

- **Los generadores son la fuente única.** La metadata, los CSV y las semillas salen de scripts
  versionados; no se editan a mano. Cambiar de cliente pasa a ser cambiar datos, no reescribir.
- **Un commit por fase.** Permite reconstruir en otra org siguiendo `git log` y volver atrás una
  fase sin perder las demás.
- **Usa un prefijo de cliente** en objetos, campos, clases y planes. Evita choques con la base de
  Revenue Cloud y facilita el reinicio y la limpieza.
- **Tras cargar una tabla de decisión, refréscala y espera a que esté *Fresh*** antes de repreciar.
  Con la tabla obsoleta, las cotizaciones calculan con los valores anteriores.
- **Despliega antes de cargar.** Los planes de datos fallan si los campos que referencian aún no
  están en la org.

## Apex

- **Apex no distingue mayúsculas.** Una variable local `nombre` tapa una constante `NOMBRE` de la
  clase. No reutilices nombres entre constantes y variables.
- **En `Event` y `Task`, actualiza con registros nuevos** (`new Event(Id = ..., ...)`), no con los
  consultados: si la consulta filtró por `Account.…`, el update falla con *fields being
  inaccessible*.
- **`ContractItemPrice.Item` es polimórfico.** Consulta `ItemId` y resuelve después el `Product2`.
- **`reviewApprovalWorkItem`** recibe el id como `String`, y la decisión es `Approve`, con
  mayúscula.

## Revenue Cloud

- **`DocumentGenerationProcess` exige `TokenData`.** Usa el flow `RLM_DocumentGenerationCreate`
  de la base, que lo resuelve a partir del ODT de la plantilla.
- **La aprobación no cambia la etapa de la cotización.** Si la historia necesita que la etapa
  avance al aprobar, sincronízala con un flow propio.
- **Un contrato activado no se puede borrar ni cambiar de estado**, y sus `ContractItemPrice`
  tampoco se pueden borrar. El reinicio debe archivarlo (renombrar, quitar vínculos) en lugar de
  borrarlo.
- **Las cotizaciones solo aplican precios de contrato a través de `Quote.PricingContractId`.** Un
  contrato de ensayo deja de aplicar en cuanto las cotizaciones nuevas no lo referencian. Si la
  demo rellena ese campo desde el contrato vigente de la cuenta (con un flow propio), el reinicio
  solo tiene que devolver la cuenta a ese contrato.

## LWC y agentes

- **Las horas que muestra un LWC usan la zona horaria del usuario de Salesforce**
  (`@salesforce/i18n/timeZone`), no la del navegador.
- **Jest:** un módulo de estilos compartido necesita `moduleNameMapper` en `jest.config.js`, y los
  wires de Apex necesitan mocks explícitos con `createApexTestWireAdapter`.

## Reinicio y ensayo

- **Marca los registros que crea la demo** (por ejemplo, un marcador en `Description`). El
  reinicio borra por marcador sin tocar los datos semilla.
- **Las semillas con fechas absolutas caducan.** Genera fechas relativas a hoy o desplaza la
  agenda en el reinicio: calcula el desfase entre un evento ancla y hoy y mueve con él eventos,
  tareas y cierres. Anota qué fechas no se mueven (por ejemplo, la vigencia de un contrato
  activado) y cuándo hay que volver a sembrar.
- **Si una semilla con fechas absolutas se vuelve a ejecutar, reinicia después** para traer la
  agenda a hoy.
- **Cada ensayo puede dejar residuos que no se pueden borrar** (contratos archivados con sus
  precios). Anótalo en la guía para que no sorprenda.
- **El ensayo sin interfaz necesita tres piezas:** un harness que ejecuta la lógica real del LWC
  contra la org, un script Apex por paso fuera del LWC (aprobar, generar PDF, aceptar...) y un
  script que encadena reinicio, escenas, comprobaciones y reinicio final, guardando el registro.
