import pytest
from google.auth.exceptions import GoogleAuthError
from gspread.exceptions import WorksheetNotFound

from app import create_app
from services import google_sheets


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    return app.test_client()


def _falha(erro):
    def funcao(*args):
        raise erro

    return funcao


def test_aba_existente(client, monkeypatch):
    monkeypatch.setattr(google_sheets, "ler_aba", lambda n: (["Col"], [["valor-1"]]))
    resposta = client.get("/planilhas/Chamados")
    assert resposta.status_code == 200
    assert "valor-1" in resposta.text


def test_aba_inexistente(client, monkeypatch):
    monkeypatch.setattr(google_sheets, "ler_aba", _falha(WorksheetNotFound("x")))
    assert client.get("/planilhas/x").status_code == 404


@pytest.mark.parametrize("url", ["/planilhas", "/planilhas/Chamados"])
def test_erro_de_credencial(client, monkeypatch, url):
    erro = _falha(GoogleAuthError("/caminho/secreto.json"))
    monkeypatch.setattr(google_sheets, "listar_abas", erro)
    monkeypatch.setattr(google_sheets, "ler_aba", erro)
    resposta = client.get(url, follow_redirects=True)
    assert "Não foi possível acessar a planilha" in resposta.text
    assert "secreto" not in resposta.text


def test_lista_vazia(client, monkeypatch):
    monkeypatch.setattr(google_sheets, "listar_abas", list)
    assert "Nenhuma aba encontrada" in client.get("/planilhas").text


def test_nome_longo_nao_chama_api(client, monkeypatch):
    monkeypatch.setattr(google_sheets, "ler_aba", _falha(AssertionError("chamou")))
    assert client.get("/planilhas/" + "a" * 101).status_code == 404
