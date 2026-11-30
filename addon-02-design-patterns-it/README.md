# AddOn 2 · Patrones de diseño para automatización de TI

Una automatización que verifica servicios y, cuando uno cae, avisa por varios canales y abre el incidente en la herramienta ITSM, sin código espagueti: agregar un canal o cambiar de herramienta es escribir una clase, no reescribir el script.

## Patrones y dónde están

| Patrón | Archivo | Qué resuelve |
| --- | --- | --- |
| Strategy | `notificacion/canal.py`, `notificacion/canales/` | Un notificador por canal con la misma interfaz |
| Factory Method | `notificacion/fabrica.py` | Crear el notificador desde la configuración |
| Facade | `notificacion/comunicador.py` | Avisar a todos los canales con una llamada y aislar las fallas |
| Observer | `comun/eventos.py` | El verificador publica `servicio_caido`; cada suscriptor reacciona |
| Adapter | `incidentes/servicenow.py` | La API de la herramienta ITSM detrás de `RegistroIncidentes` |
| Decorator | `comun/resiliencia.py` | `@reintentar` con espera creciente |
| Template Method | `verificacion/verificador.py` | Pasos fijos de la verificación; cada tipo redefine `chequear` |
| Singleton (al estilo Python) | `comun/config.py` | La configuración se lee una vez por ejecución |

## Arquitectura: Screaming Architecture simple

Las carpetas gritan lo que hace la solución, no con qué está hecha. La lógica (`verificacion/`) solo conoce interfaces y `__main__.py` es el único archivo que arma las piezas concretas.

```text
addon-02-design-patterns-it/
├── pyproject.toml
├── .env.example                  nombres de variables, sin valores
├── src/automatizacion_servicios/
│   ├── verificacion/             verifico servicios
│   ├── notificacion/             aviso a las personas
│   │   └── canales/              correo, Teams, Slack, Google Chat
│   ├── incidentes/               registro en ITSM
│   ├── comun/                    eventos, resiliencia, http, config
│   └── __main__.py               arma todo y ejecuta
└── tests/                        pruebas con servicios simulados
```

## Descargar el código

El repositorio es público: no necesitas cuenta de GitHub para descargarlo.

| Opción | Cómo | Cuándo |
| --- | --- | --- |
| Clonar con Git | `git clone https://github.com/amc-sre-tools/automation-patterns-labs.git` y luego `cd automation-patterns-labs/addon-02-design-patterns-it` | Quieres recibir actualizaciones con `git pull` |
| Descargar ZIP | En https://github.com/amc-sre-tools/automation-patterns-labs pulsa **Code** y luego **Download ZIP**; descomprime y abre la carpeta `addon-02-design-patterns-it` | No tienes Git o solo quieres copiar los archivos |
| Copiar un archivo | Abre el archivo en GitHub y usa **Copy raw file** o **Download raw file** | Necesitas una sola pieza, por ejemplo un canal |

## Preparar el entorno y ejecutar

Guía completa para Windows, Linux y macOS, con `python -m venv` o con `uv`: [docs/entorno-python.md](../docs/entorno-python.md). El proyecto se instala como paquete (`pyproject.toml`):

| Paso | Windows (PowerShell) | Linux y macOS |
| --- | --- | --- |
| Crear el entorno con venv | `py -m venv .venv` | `python3 -m venv .venv` |
| Crear el entorno con uv | `uv venv` | `uv venv` |
| Activar | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Instalar (venv) | `python -m pip install -e ".[dev]"` | `python -m pip install -e ".[dev]"` |
| Instalar (uv) | `uv pip install -e ".[dev]"` | `uv pip install -e ".[dev]"` |

Define las variables de los canales y de la herramienta ITSM que vas a usar (lista completa en `.env.example`) y ejecuta:

```powershell
# Windows (PowerShell)
$env:CANALES = "teams,correo"
$env:TEAMS_WORKFLOW_URL = "<url del flujo de Workflows>"
python -m automatizacion_servicios
```

```bash
# Linux y macOS
export CANALES="teams,correo"
export TEAMS_WORKFLOW_URL="<url del flujo de Workflows>"
python -m automatizacion_servicios
```

Con uv, sin activar el entorno: `uv run python -m automatizacion_servicios`. Si `CANALES` o `SN_INSTANCIA` no están definidas, la verificación corre igual y solo deja el log. Antes de ejecutar, cambia `INVENTARIO` en `__main__.py` por los servicios de tu plataforma o de un ambiente de pruebas.

### Canales

| Canal | Variable | Cómo se obtiene |
| --- | --- | --- |
| Microsoft Teams | `TEAMS_WORKFLOW_URL` | En el canal: Workflows, plantilla para publicar en un canal al recibir una solicitud de webhook |
| Slack | `SLACK_WEBHOOK_URL` | App de Slack con webhooks entrantes activados |
| Google Chat | `GCHAT_WEBHOOK_URL` | En el espacio: Apps e integraciones, Webhooks. Google Meet es para videollamadas; los avisos escritos van a Google Chat |
| Correo | `SMTP_*` | Servidor SMTP corporativo y una cuenta de servicio |

## Salida esperada

Con `CANALES=teams,slack,google_chat`, un SQL Server caído y el webhook de Slack con error (identificadores ilustrativos):

```text
06:30:04 ERROR verificador FALLA sqlserver: TimeoutError
06:30:05 ERROR comunicador No se pudo avisar por slack: slack: HTTP Error 500: Internal Server Error
06:30:05 INFO  incidentes Incidente INC0012345 creado para sqlserver (SEV2, grupo DBA SQL Server)
```

Teams y Google Chat reciben el aviso, Slack falla sin detener a los demás y ServiceNow crea el incidente.

## Agregar un canal nuevo

1. Crea `notificacion/canales/<canal>.py` con una clase que tenga `nombre` y `enviar(mensaje)`, con su docstring.
2. Regístrala en `_CONSTRUCTORES` de `notificacion/fabrica.py`.
3. Agrega su variable a `.env.example` y una prueba en `tests/`.

Nada más cambia: ni el verificador, ni el comunicador, ni los otros canales.

## Pruebas y calidad

```bash
python -m pytest          # o: uv run pytest
ruff check ..
```

Las pruebas levantan un servidor HTTP simulado: no envían mensajes reales ni abren tickets.

## Pendientes de adaptación

- La herramienta ITSM de tu organización, sus campos obligatorios y su matriz de prioridad: el ejemplo usa la API de tablas de ServiceNow.
- Antes de reintentar la creación de un ticket, envía un identificador de correlación para no crear duplicados.

## Referencias

- [Patrones de diseño, Refactoring.Guru](https://refactoring.guru/es/design-patterns) y [ejemplos en Python](https://refactoring.guru/es/design-patterns/python).
- [Screaming Architecture, Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2011/09/30/Screaming-Architecture.html).
- [PEP 257](https://peps.python.org/pep-0257/) y [guía de estilo de Google para Python](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings).
