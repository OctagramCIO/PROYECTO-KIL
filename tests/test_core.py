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
