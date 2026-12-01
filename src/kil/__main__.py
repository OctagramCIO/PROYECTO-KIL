"""Interfaz de consola de KIL."""
import json
import logging
from pathlib import Path

from .core import list_processes, scan_local_ports
from .detection import evaluate_ports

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
            findings = evaluate_ports(results)
            for finding in findings:
                print(f"[REVISAR] {finding.severity} | {finding.rule_id} | Puerto {finding.port}: {finding.description}")
                print(f"  Recomendación: {finding.recommendation}")
            if findings:
                save_event("security_findings", [finding.to_record() for finding in findings])
            else:
                print("Sin hallazgos para las reglas configuradas.")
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
