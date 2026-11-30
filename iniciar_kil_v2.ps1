# KIL v2 - Integracion incremental sobre la rama de desarrollo
$ErrorActionPreference = "Stop"
if ((git branch --show-current).Trim() -ne "desarrollo/kil-v2") { throw "Cambia primero a desarrollo/kil-v2" }
$pendientes = @(git status --porcelain | Where-Object {
    $_ -notmatch '^\s*M\s+iniciar_kil_v2\.ps1$'
})

if ($pendientes.Count -gt 0) {
    throw "Hay otros cambios pendientes. Revisa git status."
}

Write-Host "Verificacion de Git completada."
if (-not (Test-Path "src/seguridad_menu.py")) { throw "Ejecuta este script desde la raiz de PROYECTO-KIL" }
Write-Host "Instalando nueva arquitectura sin borrar archivos originales..."
New-Item -ItemType Directory -Force -Path "src/kil" | Out-Null
@'
"""KIL: utilidades de monitoreo defensivo local."""
'@ | Set-Content -Path 'src/kil/__init__.py' -Encoding utf8
New-Item -ItemType Directory -Force -Path "src/kil" | Out-Null
@'
"""Escaneo TCP local e inventario de procesos."""
from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass

import psutil


@dataclass(frozen=True)
class PortResult:
    port: int
    status: str
    detail: str = ""


def scan_local_ports(ports: list[int], timeout: float = 0.5) -> list[PortResult]:
    """Inspecciona exclusivamente 127.0.0.1; no clasifica un puerto abierto como amenaza."""
    if not 0 < timeout <= 10:
        raise ValueError("timeout debe estar entre 0 y 10 segundos")
    results = []
    for port in ports:
        if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
            raise ValueError(f"Puerto inválido: {port!r}")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=timeout):
                results.append(PortResult(port, "ABIERTO"))
        except ConnectionRefusedError:
            results.append(PortResult(port, "CERRADO"))
        except (socket.timeout, TimeoutError):
            results.append(PortResult(port, "SIN_RESPUESTA", "Tiempo de espera agotado"))
        except OSError as exc:
            results.append(PortResult(port, "ERROR", str(exc)))
    return results


def list_processes() -> list[dict[str, object]]:
    """Devuelve procesos visibles; no infiere peligrosidad a partir de sus nombres."""
    processes = []
    for process in psutil.process_iter(attrs=["pid", "name"]):
        try:
            info = process.info
            processes.append({"pid": info.get("pid"), "name": info.get("name") or "DESCONOCIDO"})
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return processes
'@ | Set-Content -Path 'src/kil/core.py' -Encoding utf8
New-Item -ItemType Directory -Force -Path "src/kil" | Out-Null
@'
"""Interfaz de consola de KIL."""
import json
import logging
from pathlib import Path

from .core import list_processes, scan_local_ports

PORTS = [21, 22, 80, 443, 3306]
LOG_DIR = Path(__file__).resolve().parents[2] / "logs"


def save_event(kind: str, records: list[dict]) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with (LOG_DIR / "eventos.jsonl").open("a", encoding="utf-8") as handle:
        from datetime import datetime, timezone
        handle.write(json.dumps({"timestamp": datetime.now(timezone.utc).isoformat(), "type": kind, "records": records}, ensure_ascii=False) + "\n")


def main() -> None:
    while True:
        print("\n=== KIL | Monitoreo defensivo local ===")
        print("1. Escanear puertos locales")
        print("2. Inventariar procesos")
        print("3. Salir")
        try:
            option = input("Opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nFinalizando KIL.")
            break
        if option == "1":
            results = scan_local_ports(PORTS)
            for item in results:
                print(f"{item.port}: {item.status}" + (f" ({item.detail})" if item.detail else ""))
            save_event("port_scan", [vars(item) for item in results])
        elif option == "2":
            processes = list_processes()
            for item in processes:
                print(f"PID {item['pid']}: {item['name']}")
            save_event("process_inventory", processes)
        elif option == "3":
            print("Hasta pronto.")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
'@ | Set-Content -Path 'src/kil/__main__.py' -Encoding utf8
New-Item -ItemType Directory -Force -Path "tests" | Out-Null
@'
from unittest.mock import patch

import pytest

from kil.core import scan_local_ports


def test_invalid_port():
    with pytest.raises(ValueError):
        scan_local_ports([0])


def test_refused_port_is_closed():
    with patch("kil.core.socket.create_connection", side_effect=ConnectionRefusedError):
        result = scan_local_ports([80])
    assert result[0].status == "CERRADO"


def test_timeout_is_not_closed():
    with patch("kil.core.socket.create_connection", side_effect=TimeoutError):
        result = scan_local_ports([80])
    assert result[0].status == "SIN_RESPUESTA"


def test_open_port():
    class FakeSocket:
        def __enter__(self): return self
        def __exit__(self, *_): return False
    with patch("kil.core.socket.create_connection", return_value=FakeSocket()):
        result = scan_local_ports([443])
    assert result[0].status == "ABIERTO"
'@ | Set-Content -Path 'tests/test_core.py' -Encoding utf8
New-Item -ItemType Directory -Force -Path "." | Out-Null
@'
-r requirements.txt
pytest>=8,<10
'@ | Set-Content -Path 'requirements-dev.txt' -Encoding utf8
$ignore = ".gitignore"
$existing = if (Test-Path $ignore) { Get-Content $ignore -Raw } else { "" }
foreach ($entry in @(".venv/", "__pycache__/", ".pytest_cache/", "*.py[cod]", "logs/eventos.jsonl")) {
    if ($existing -notmatch [regex]::Escape($entry)) {
        Add-Content -Path $ignore -Value $entry
        $existing += "`n$entry"
    }
}
Write-Host "Archivos creados. Ahora ejecuta:"
Write-Host "py -m venv .venv"
Write-Host ".\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt"
Write-Host '$env:PYTHONPATH = "src"'
Write-Host ".\.venv\Scripts\python.exe -m pytest -q"
Write-Host ".\.venv\Scripts\python.exe -m kil"
Write-Host "Revisa git diff antes de crear el commit."
