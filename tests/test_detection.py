import pytest
from kil.core import PortResult
from kil.detection import PortRule, evaluate_ports


def test_open_port_matching_rule_generates_finding():
    findings = evaluate_ports([PortResult(3306, 'ABIERTO')])
    assert len(findings) == 1
    assert findings[0].rule_id == 'KIL-TCP-003'
    assert findings[0].evidence['host'] == '127.0.0.1'


def test_closed_port_does_not_generate_finding():
    assert evaluate_ports([PortResult(3306, 'CERRADO')]) == []


def test_timeout_does_not_generate_finding():
    assert evaluate_ports([PortResult(3306, 'SIN_RESPUESTA')]) == []


def test_unconfigured_open_port_does_not_generate_finding():
    assert evaluate_ports([PortResult(443, 'ABIERTO')]) == []


def test_custom_rule():
    rule = PortRule('CUSTOM-001', 8080, 'INFORMATIVA', 'Puerto de prueba.', 'Verificar uso.')
    assert evaluate_ports([PortResult(8080, 'ABIERTO')], [rule])[0].severity == 'INFORMATIVA'


def test_invalid_severity_rejected():
    with pytest.raises(ValueError):
        PortRule('BAD', 80, 'CRITICA', 'x', 'y')
