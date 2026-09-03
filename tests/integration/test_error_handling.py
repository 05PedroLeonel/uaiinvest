"""Testes do envelope de erro da API (docs/API_CONTRACT.md).

Toda resposta de erro precisa sair como JSON com `error`, `detail` e
`request_id`. Um erro que escapa dos handlers vira 500 em `text/plain` sem
`request_id`, e o incidente fica sem rastro correlacionável nos logs.
"""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_integrity_error_returns_409_with_envelope(app_client: AsyncClient) -> None:
    """FK para sessão inexistente → 409 com envelope, não 500 cru.

    Regressão da Fase 1: o `IntegrityError` do SQLAlchemy escapava dos
    exception handlers e o cliente recebia "Internal Server Error" em
    text/plain. Confirmado contra Postgres real
    (`chat_messages_session_id_fkey`).
    """
    resp = await app_client.post(
        "/api/v1/support/chat",
        json={"session_id": str(uuid.uuid4()), "message": "sessao que nao existe"},
    )

    assert resp.status_code == 409
    assert resp.headers["content-type"].startswith("application/json")

    body = resp.json()
    assert body["error"] == "DataIntegrityError"
    assert body["detail"]
    assert body["request_id"]

    # O request_id do corpo tem que bater com o do header, senão a correlação
    # entre resposta e log não funciona.
    assert body["request_id"] == resp.headers["X-Request-ID"]


@pytest.mark.asyncio
async def test_integrity_error_nao_vaza_detalhe_do_banco(app_client: AsyncClient) -> None:
    """O `detail` não pode expor nome de tabela/constraint ao cliente."""
    resp = await app_client.post(
        "/api/v1/support/chat",
        json={"session_id": str(uuid.uuid4()), "message": "teste"},
    )

    detail = resp.json()["detail"].lower()
    assert "chat_messages" not in detail
    assert "fkey" not in detail
    assert "constraint" not in detail


@pytest.mark.asyncio
async def test_erro_de_dominio_mantem_envelope(app_client: AsyncClient) -> None:
    """404 de perfil inexistente também segue o envelope (não regrediu)."""
    resp = await app_client.get(f"/api/v1/profile/{uuid.uuid4()}")

    assert resp.status_code == 404
    body = resp.json()
    assert body["error"] == "ValidationError"
    assert body["request_id"] == resp.headers["X-Request-ID"]


@pytest.mark.asyncio
async def test_erro_de_schema_retorna_422_com_envelope(app_client: AsyncClient) -> None:
    """422 de validação segue o envelope, não o formato nativo do Pydantic.

    Antes deste handler o FastAPI respondia `{"detail": [{...}]}`, divergindo
    do contrato de docs/API_CONTRACT.md e obrigando o frontend a tratar dois
    formatos de erro diferentes.
    """
    resp = await app_client.post(
        "/api/v1/support/chat",
        json={"session_id": "nao-e-uuid", "message": ""},
    )

    assert resp.status_code == 422
    body = resp.json()
    assert body["error"] == "ValidationError"
    assert body["detail"]
    assert body["request_id"] == resp.headers["X-Request-ID"]

    # `fields` permite ao frontend marcar o campo errado no formulário.
    campos = {item["field"] for item in body["fields"]}
    assert campos == {"body.session_id", "body.message"}
    assert all(item["message"] for item in body["fields"])


@pytest.mark.asyncio
async def test_erro_de_schema_nao_devolve_o_valor_enviado(app_client: AsyncClient) -> None:
    """O corpo do 422 não pode replicar o conteúdo que o usuário mandou.

    Regressão: o 422 nativo do Pydantic inclui a chave `input` com o valor
    recebido. Numa `message` acima de 8000 caracteres isso devolveria a
    conversa inteira ao cliente — e daí para o log do frontend (Seção 13.2).
    """
    segredo = "PALAVRA-SECRETA-DO-USUARIO"
    resp = await app_client.post(
        "/api/v1/support/chat",
        json={"session_id": str(uuid.uuid4()), "message": segredo * 400},
    )

    assert resp.status_code == 422
    assert segredo not in resp.text
    assert "input" not in resp.json()


@pytest.mark.asyncio
async def test_rota_inexistente_retorna_404_com_envelope(app_client: AsyncClient) -> None:
    """404 de rota também segue o envelope, com `request_id` correlacionável."""
    resp = await app_client.get("/api/v1/rota-que-nao-existe")

    assert resp.status_code == 404
    body = resp.json()
    assert body["error"] == "NotFound"
    assert body["detail"]
    assert body["request_id"] == resp.headers["X-Request-ID"]


@pytest.mark.asyncio
async def test_metodo_nao_permitido_mantem_envelope_e_header_allow(
    app_client: AsyncClient,
) -> None:
    """405 sai no envelope sem perder o header `Allow` da resposta."""
    resp = await app_client.get("/api/v1/support/chat")

    assert resp.status_code == 405
    assert resp.json()["error"] == "MethodNotAllowed"
    assert "Allow" in resp.headers
