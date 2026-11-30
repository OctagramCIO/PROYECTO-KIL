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
