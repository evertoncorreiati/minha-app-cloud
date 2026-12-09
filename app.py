"""API REST stateless de monitoramento de estufa (Lab 1 - Modulo 2).

Cada sensor da estufa e cadastrado/atualizado via PUT. A API nao guarda
nada entre requisicoes (stateless): valida o corpo e devolve o resultado.
"""
import json
import logging
import time
import uuid

from flask import Flask, g, jsonify, request

# Identificacao do aluno definida pela docencia
ALUNO_ID = "aluno-1313"
SERVICO = f"estufa-api-{ALUNO_ID}"
TIPOS_VALIDOS = {"temperatura", "umidade", "luminosidade", "solo"}
INICIO = time.time()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(SERVICO)


@app.before_request
def abrir_requisicao():
    # Reaproveita o X-Request-Id do cliente ou gera um novo (rastreabilidade)
    g.request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
    g.inicio = time.perf_counter()


@app.after_request
def fechar_requisicao(resposta):
    resposta.headers["X-Request-Id"] = g.request_id
    resposta.headers["X-Aluno-Id"] = ALUNO_ID
    resposta.headers["X-Servico"] = SERVICO
    # Log estruturado em JSON: uma linha por requisicao
    log.info(json.dumps({
        "servico": SERVICO,
        "request_id": g.request_id,
        "metodo": request.method,
        "rota": request.path,
        "status": resposta.status_code,
        "duracao_ms": round((time.perf_counter() - g.inicio) * 1000, 2),
    }))
    return resposta


def erro(status, codigo, mensagem, **extra):
    corpo = {"erro": {"codigo": codigo, "mensagem": mensagem, **extra},
             "request_id": g.request_id, "servico": SERVICO}
    return jsonify(corpo), status


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "aluno_id": ALUNO_ID,
        "servico": SERVICO,
        "uptime_s": round(time.time() - INICIO, 1),
    }), 200


@app.route("/sensores/<sensor_id>", methods=["PUT"])
def atualizar_sensor(sensor_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return erro(400, "JSON_INVALIDO",
                    "envie um objeto JSON com Content-Type: application/json")

    if not str(dados.get("nome", "")).strip():
        return erro(400, "CAMPO_OBRIGATORIO", "campo 'nome' obrigatorio",
                    campo="nome", sensor_id=sensor_id)

    tipo = dados.get("tipo", "temperatura")
    if tipo not in TIPOS_VALIDOS:
        return erro(400, "TIPO_INVALIDO", f"tipo deve ser um de {sorted(TIPOS_VALIDOS)}",
                    campo="tipo")

    leitura = dados.get("leitura")
    if leitura is not None and not isinstance(leitura, (int, float)):
        return erro(400, "LEITURA_INVALIDA", "leitura deve ser numerica", campo="leitura")

    return jsonify({
        "sensor_id": sensor_id,
        "nome": dados["nome"].strip(),
        "tipo": tipo,
        "leitura": leitura,
        "servico": SERVICO,
        "request_id": g.request_id,
    }), 200


@app.errorhandler(404)
def rota_inexistente(_e):
    return erro(404, "ROTA_INEXISTENTE", f"rota {request.path} nao existe")


@app.errorhandler(405)
def metodo_invalido(_e):
    return erro(405, "METODO_NAO_PERMITIDO", f"{request.method} nao e aceito em {request.path}")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
