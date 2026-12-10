"""Rotas de visualização das abas da planilha de chamados."""
import logging

from flask import abort, flash, redirect, render_template, url_for
from google.auth.exceptions import GoogleAuthError
from gspread.exceptions import GSpreadException, WorksheetNotFound

from services import google_sheets

logger = logging.getLogger(__name__)

# ValueError: arquivo de credencial com JSON ou formato inválido
ERROS_PLANILHA = (GSpreadException, GoogleAuthError, OSError, KeyError, ValueError)
MAX_NOME_ABA = 100
MENSAGEM_ERRO = "Não foi possível acessar a planilha. Tente novamente mais tarde."


def planilhas():
    """Lista as abas disponíveis para seleção."""
    try:
        abas = google_sheets.listar_abas()
    except ERROS_PLANILHA:
        logger.exception("Falha ao listar as abas")
        flash(MENSAGEM_ERRO, "error")
        abas = []
    return render_template("planilhas.html", abas=abas)


def planilha_aba(nome_aba):
    """Mostra o conteúdo de uma aba específica."""
    if len(nome_aba) > MAX_NOME_ABA or not nome_aba.isprintable():
        abort(404)
    try:
        cabecalho, linhas = google_sheets.ler_aba(nome_aba)
    except WorksheetNotFound:  # antes de ERROS_PLANILHA: é subclasse dela
        abort(404)
    except ERROS_PLANILHA:
        logger.exception("Falha ao ler a aba %r", nome_aba)
        flash(MENSAGEM_ERRO, "error")
        return redirect(url_for("planilhas"))
    return render_template(
        "planilha_aba.html", nome_aba=nome_aba, cabecalho=cabecalho, linhas=linhas
    )


def registrar(app):
    r = app.add_url_rule
    r("/planilhas", "planilhas", planilhas)
    r("/planilhas/<path:nome_aba>", "planilha_aba", planilha_aba)
