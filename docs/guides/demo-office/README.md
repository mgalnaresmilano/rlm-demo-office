# Oficina de demos de Revenue Cloud

Un equipo de subagentes de Cursor que prepara demos de Revenue Cloud para un cliente: investiga,
diseña, construye datos y metadata, escribe el guion y ensaya. Copia el patrón de
[Don't Be Michael](https://github.com/agentvivekkumar/dontbemichael): un orquestador que reparte,
especialistas con su puesto y sus rutas, un board por cliente, memoria compartida entre demos y
solo las decisiones importantes suben a la persona.

## El equipo

| Subagente | Qué hace | Escribe en |
|---|---|---|
| [`director-demo`](../../../.cursor/agents/director-demo.md) | Convierte el brief en fases, reparte, lleva el board y escala decisiones | board, discovery, bandeja de lecciones |
| [`investigador-cliente`](../../../.cursor/agents/investigador-cliente.md) | Discovery con fuentes públicas; único con web; solo lectura | nada (devuelve el discovery al director) |
| [`arquitecto-rlm`](../../../.cursor/agents/arquitecto-rlm.md) | Casos de uso → capacidades, escenas, reparto y aceptación | `plan-<c>.md` |
| [`constructor-datos`](../../../.cursor/agents/constructor-datos.md) | Catálogo, precios, planes SFDMU, datos de demo y semillas | rutas de datos de `REPO` |
| [`constructor-metadata`](../../../.cursor/agents/constructor-metadata.md) | Objetos, Apex, LWC, flows, páginas, documentos; despliegue y tests | rutas de metadata de `REPO` |
| `agentforce-builder` (nivel usuario, ya existente) | Agentes de Agentforce de la demo | sus bundles |
| [`guionista`](../../../.cursor/agents/guionista.md) | Guion clic a clic, chuleta, versión corta, resumen comercial | `guion/` |
| [`ensayador`](../../../.cursor/agents/ensayador.md) | Reinicio, ensayo sin interfaz, comprobación de cifras, lecciones | scripts de ensayo, `ensayos/` |

Las reglas comunes (rutas, datos del cliente, org, formato de informe, escalado y anti-bucles)
están en el [protocolo](protocolo.md), que todos leen al empezar.

## Cómo se usa

1. Abre en Cursor el repositorio de la demo, dentro de la carpeta del cliente:

   ```text
   Demos/<Cliente>/
   ├── <repo de la demo>/      ← REPO: código, metadata y datos
   └── oficina/                ← documentos del cliente, fuera de git
       ├── demo-board.md
       ├── discovery-<c>.md
       ├── plan-<c>.md
       ├── fuentes/            ← documentos confidenciales; nunca al investigador
       ├── guion/
       └── ensayos/
   ```

2. Pide la demo con un brief: «prepara la demo de <cliente>, org `<alias>`, casos de uso …», o
   invoca al director directamente con `/director-demo <brief>`.
3. El agente principal delega en `director-demo`, que reparte por olas: investigador y arquitecto a
   la vez; después constructores, guionista y `agentforce-builder` a la vez; al final, el ensayador.
4. Cuando algo necesita tu decisión (org, alcance, borrados, publicar agentes, repos públicos), el
   director lo devuelve y el agente principal te lo pregunta. Lo demás lo decide y lo anota.

Para una demo nueva de Revenue Cloud, crea antes el repositorio desde `bgaldino/rlm-base-dev`
(clon completo) y comprueba que es **privado** si va a llevar datos reales del cliente.

## Dónde vive cada cosa

| Pieza | Ubicación | Versionado |
|---|---|---|
| Subagentes | `.cursor/agents/` de este repo, enlazados en `~/.cursor/agents/` | sí, público |
| Protocolo, lecciones curadas, plantilla del board | `docs/guides/demo-office/` | sí, público |
| Enlace a la oficina | `~/.cursor/demo-office/oficina` → este clon | no |
| Bandeja de lecciones nuevas | `~/.cursor/demo-office/lecciones-bandeja.md` | no, privada |
| Board y documentos de cada cliente | `Demos/<Cliente>/oficina/` | no |
| Código, metadata y datos de cada demo | repositorio de la demo | sí, en ese repo |

Aquí solo va lo genérico. Nada de clientes entra en este repositorio, que es público.

## Instalación

Desde la raíz de este clon:

```bash
python3 scripts/demo_office/instalar_oficina.py --dry-run   # qué haría
python3 scripts/demo_office/instalar_oficina.py             # enlaces en ~/.cursor
```

El instalador enlaza los subagentes en `~/.cursor/agents/`, crea `~/.cursor/demo-office/oficina` y
la bandeja privada. Es idempotente y no sustituye ficheros que no instaló él. Los enlaces apuntan a
la rama que tengas activa en este clon: si cambias a una rama sin `.cursor/agents/`, los subagentes
desaparecen hasta que vuelvas.

Comprueba en un chat nuevo que Cursor los ve (escribe `/director-demo`, o mira la lista de
subagentes en *Settings → Customize*). La documentación de Cursor no dice si sigue enlaces
simbólicos en `~/.cursor/agents/`; si no aparecen, instala copias:

```bash
python3 scripts/demo_office/instalar_oficina.py --copiar    # repetir tras cada cambio
```

`--desinstalar` quita lo instalado y conserva la bandeja.

## Lecciones

- Al empezar, todos leen [lecciones.md](lecciones.md) y la bandeja privada.
- Los especialistas apuntan lecciones nuevas en su informe; el director las añade a la bandeja.
- De vez en cuando, pide al agente principal que revise la bandeja y proponga qué lecciones
  genéricas pasan a [lecciones.md](lecciones.md). Entran por pull request y sin datos del cliente.

## Ensayo programado

La mañana de la presentación, desde el repositorio de la demo:

```text
/loop 2h usa el subagente ensayador para reiniciar y ensayar la demo según CLIENTE/oficina/demo-board.md
```

## Límites conocidos

- **Anidamiento:** el agente principal y sus subagentes directos pueden lanzar subagentes; los
  lanzados por un subagente, no. Con la cadena agente principal → director → especialistas, el
  director reparte pero los especialistas no delegan; por eso las peticiones entre ellos pasan
  por el director.
- **Web:** Cursor no permite quitar la web a un solo subagente. `investigador-cliente` es de solo
  lectura (no escribe ni ejecuta lo que traiga de internet), y la prohibición de web al resto es una
  regla del protocolo, no un bloqueo técnico.
- **Alcance de `~/.cursor/agents/`:** los subagentes de usuario se cargan en el editor, no en
  `cursor-agent` ni en los Cloud Agents. Allí solo están cuando el proyecto abierto es esta oficina,
  que los trae en `.cursor/agents/`.
- **Reglas y skills:** no está documentado si un subagente recibe las reglas del proyecto; por eso
  cada uno lee el protocolo y sus skills de forma explícita.
