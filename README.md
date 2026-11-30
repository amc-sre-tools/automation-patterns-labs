# automation-patterns-labs

Laboratorios de patrones de diseño y arquitectura simple para automatizaciones de operaciones de TI: código listo para copiar, documentado y con pruebas. Forma parte de **amc-sre-tools**, una colección de repositorios por categoría (no un mega-repo).

| Laboratorio | Qué aprendes | Carpeta |
| --- | --- | --- |
| AddOn 2 · Patrones de diseño para automatización de TI | Avisar por correo, Teams, Slack y Google Chat y registrar incidentes en la herramienta ITSM con Strategy, Factory Method, Facade, Observer, Adapter, Decorator y Template Method, sobre una Screaming Architecture simple | [`addon-02-design-patterns-it`](addon-02-design-patterns-it/) |

## Descargar

- Clonar: `git clone https://github.com/amc-sre-tools/automation-patterns-labs.git`
- Sin Git: en esta página pulsa **Code** y luego **Download ZIP**.

## Preparar Python

Windows, Linux y macOS, con `python -m venv` o con `uv`: [docs/entorno-python.md](docs/entorno-python.md).

## Convenciones

- Python 3.10 o superior, solo librería estándar en tiempo de ejecución.
- Docstrings en estilo Google ([PEP 257](https://peps.python.org/pep-0257/)) en cada interfaz, clase y método.
- Identificadores en español para que coincidan con el material de formación.
- Calidad: `ruff check .` y `pytest` en cada cambio (ver `.github/workflows/ci.yml`).

## Repositorios relacionados

- [observability-labs](https://github.com/amc-sre-tools/observability-labs): automatización Python con observabilidad nativa (AddOn 1). El trace_id que viaja en los avisos de este repositorio viene de ahí.

## Licencia

[MIT](LICENSE).
