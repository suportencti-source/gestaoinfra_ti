"""Rotas da tela de chamados, alimentada pelas abas da planilha exportada."""
import logging

from flask import abort, flash, render_template, request
from google.auth.exceptions import GoogleAuthError
from gspread.exceptions import GSpreadException

from services import google_sheets

logger = logging.getLogger(__name__)

erros_planilha = (GSpreadException, GoogleAuthError, OSError, KeyError, ValueError)
MENSAGEM_ERRO = "Não foi possível acessar a planilha. Tente novamente mais tarde."


def chamados():
    """Lista as abas como filtros e mostra os chamados da aba escolhida."""
    try:
        abas = google_sheets.listar_abas()
    except erros_planilha:
        logger.exception("Falha ao listar as abas")
        flash(MENSAGEM_ERRO, "error")
        abas = []

    aba_atual = request.args.get("aba") or (abas[0] if abas else None)
    if aba_atual and aba_atual not in abas:
        abort(404)

    cabecalho, linhas = [], []
    if aba_atual:
        try:
            cabecalho, linhas = google_sheets.ler_aba(aba_atual)
        except erros_planilha:
            logger.exception("Falha ao ler a aba %r", aba_atual)
            flash(MENSAGEM_ERRO, "error")

    return render_template(
        "chamados.html", abas=abas, aba_atual=aba_atual,
        cabecalho=cabecalho, linhas=linhas,
    )


def registrar(app):
    app.add_url_rule("/chamados", "chamados", chamados)