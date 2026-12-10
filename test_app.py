"""Testes automatizados da API da estufa (Lab 2 - Modulo 3)."""
import pytest

from app import ALUNO_ID, SERVICO, app

# Identificacao do aluno definida pela docencia
ALUNO_ID_ESPERADO = "aluno-1313"


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_aluno_id_no_codigo():
    assert ALUNO_ID == ALUNO_ID_ESPERADO


def test_health_responde_ok_com_aluno_id(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    corpo = r.get_json()
    assert corpo["status"] == "ok"
    assert corpo["aluno_id"] == ALUNO_ID_ESPERADO
    assert corpo["servico"] == f"estufa-api-{ALUNO_ID_ESPERADO}"


def test_headers_de_rastreabilidade(cliente):
    r = cliente.get("/health", headers={"X-Request-Id": "aluno-1313-ci-001"})
    assert r.headers["X-Aluno-Id"] == ALUNO_ID_ESPERADO
    assert r.headers["X-Servico"] == SERVICO
    assert r.headers["X-Request-Id"] == "aluno-1313-ci-001"


def test_put_sensor_valido(cliente):
    r = cliente.put("/sensores/estufa-1313-s1", json={
        "nome": "Umidade bancada 1", "tipo": "umidade", "leitura": 61.2})
    assert r.status_code == 200
    corpo = r.get_json()
    assert corpo["sensor_id"] == "estufa-1313-s1"
    assert corpo["tipo"] == "umidade"
    assert corpo["leitura"] == 61.2


def test_put_sem_nome_retorna_400(cliente):
    r = cliente.put("/sensores/estufa-1313-s1", json={"tipo": "umidade"})
    assert r.status_code == 400
    assert r.get_json()["erro"]["codigo"] == "CAMPO_OBRIGATORIO"


def test_put_tipo_invalido_retorna_400(cliente):
    r = cliente.put("/sensores/estufa-1313-s2", json={"nome": "X", "tipo": "pressao"})
    assert r.status_code == 400
    assert r.get_json()["erro"]["codigo"] == "TIPO_INVALIDO"


def test_rota_inexistente_retorna_404_em_json(cliente):
    r = cliente.get("/irrigacao")
    assert r.status_code == 404
    assert r.get_json()["erro"]["codigo"] == "ROTA_INEXISTENTE"
