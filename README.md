# minha-app-cloud: API de sensores de estufa (aluno-1313)

API REST stateless em Flask para monitorar sensores de uma estufa. Lab 1 do Módulo 2 de Computação em Nuvem.

## Rotas

| Método | Rota | O que faz |
|---|---|---|
| GET | `/health` | Mostra se a API está no ar, com `aluno_id` e uptime |
| PUT | `/sensores/<sensor_id>` | Cadastra ou atualiza um sensor (`nome` obrigatório) |

Tipos de sensor aceitos: `temperatura`, `umidade`, `luminosidade`, `solo`.

## Observabilidade

- Erros em JSON estruturado, com código, mensagem e campo (ex.: `400 CAMPO_OBRIGATORIO`).
- Header `X-Request-Id` reaproveitado do cliente ou gerado, para rastrear cada chamada.
- Log em JSON por requisição (método, rota, status, duração).

## Como rodar

```bash
python3 -m venv venv && source venv/bin/activate
pip install flask
python3 app.py
curl -v http://localhost:8080/health
```

Exemplo de chamada inválida (retorna 400):

```bash
curl -v -X PUT http://localhost:8080/sensores/estufa-1313-s1 \
  -H "Content-Type: application/json" \
  -d '{"tipo":"umidade","leitura":61.2}'
```

## Testes e CI (Lab 2)

`test_app.py` tem 7 testes com pytest: valida o `aluno_id` (aluno-1313) no código, no `/health` e no header `X-Aluno-Id`, além dos erros 400 e 404.

O workflow `.github/workflows/ci.yml` roda os testes no GitHub Actions a cada push na `main`. Se algum teste falha, o CI fica vermelho e o código quebrado não segue adiante.

```bash
pip install -r requirements.txt
pytest -v
```
