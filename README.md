# KIL v2 — propuesta inicial de refactorización

Versión experimental derivada de los archivos `seguridad_menu.py` y `seguridad_alertas.py`. No reemplaza el repositorio original.

## Alcance
- Inspección TCP únicamente de `127.0.0.1` en los puertos 21, 22, 80, 443 y 3306.
- Inventario de procesos mediante `psutil`.
- Eventos JSONL en `logs/eventos.jsonl` (la carpeta se crea al ejecutar).
- Diferencia entre puerto cerrado, abierto, sin respuesta y error.
- Sin clasificación de malware ni acciones automáticas sobre procesos.

## Ejecutar (PowerShell, desde la carpeta KIL_v2)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = 'src'
python -m kil
python -m pytest -q
```

## Notas
Las pruebas del escáner usan mocks; no requieren conectarse a puertos reales. Este prototipo no ha sido probado en tu equipo. Antes de integrar en GitHub, revisar el diff y comprobar funcionamiento en Windows.
