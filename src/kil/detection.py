"""Reglas explicables para hallazgos de exposición TCP local."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Iterable

from .core import PortResult

SEVERITIES = frozenset({'INFORMATIVA', 'BAJA', 'MEDIA', 'ALTA'})

@dataclass(frozen=True)
class PortRule:
    rule_id: str
    port: int
    severity: str
    description: str
    recommendation: str

    def __post_init__(self):
        if not self.rule_id.strip() or not 1 <= self.port <= 65535:
            raise ValueError('Regla inválida: identificador o puerto')
        if self.severity not in SEVERITIES:
            raise ValueError(f'Severidad inválida: {self.severity}')

@dataclass(frozen=True)
class Finding:
    rule_id: str
    port: int
    severity: str
    description: str
    recommendation: str
    evidence: dict[str, object]

    def to_record(self) -> dict[str, object]:
        return asdict(self)

DEFAULT_RULES = (
    PortRule('KIL-TCP-001', 21, 'MEDIA', 'Servicio FTP local accesible por TCP.', 'Confirmar necesidad y configuración segura del servicio.'),
    PortRule('KIL-TCP-002', 22, 'BAJA', 'Servicio SSH local accesible por TCP.', 'Verificar autenticación y acceso autorizado.'),
    PortRule('KIL-TCP-003', 3306, 'MEDIA', 'Puerto de base de datos MySQL local accesible por TCP.', 'Verificar que el servicio sea esperado y esté restringido.'),
)

def evaluate_ports(results: Iterable[PortResult], rules: Iterable[PortRule] = DEFAULT_RULES) -> list[Finding]:
    """Solo genera hallazgos para puertos ABIERTOS con regla explícita."""
    indexed = {}
    for rule in rules:
        indexed.setdefault(rule.port, []).append(rule)
    findings = []
    for result in results:
        if result.status != 'ABIERTO':
            continue
        for rule in indexed.get(result.port, []):
            findings.append(Finding(rule.rule_id, result.port, rule.severity, rule.description,
                                    rule.recommendation, {'host': '127.0.0.1', 'port': result.port, 'status': result.status}))
    return findings
