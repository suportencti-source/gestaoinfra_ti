"""Conexão com o Google Sheets e leitura das abas."""
import os
import time
from functools import lru_cache

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]
TTL_ABAS = 60  # segundos

_cache_abas = (0.0, None)  # (expira_em, nomes)


def _env(nome):
    valor = os.environ.get(nome)
    if not valor:
        raise KeyError(f"Variável de ambiente ausente: {nome}")
    return valor


@lru_cache(maxsize=1)
def _cliente():
    """Autentica uma única vez por processo."""
    credenciais = Credentials.from_service_account_file(
        _env("GOOGLE_CREDENTIALS_FILE"), scopes=SCOPES
    )
    return gspread.authorize(credenciais)


@lru_cache(maxsize=1)
def obter_planilha():
    """Abre a planilha de GOOGLE_SHEET_ID uma vez e a reutiliza."""
    return _cliente().open_by_key(_env("GOOGLE_SHEET_ID"))


def listar_abas():
    """Retorna os nomes das abas, com cache de TTL_ABAS para poupar cota da API."""
    global _cache_abas
    expira_em, abas = _cache_abas
    if abas is None or time.monotonic() >= expira_em:
        abas = [aba.title for aba in obter_planilha().worksheets()]
        _cache_abas = (time.monotonic() + TTL_ABAS, abas)
    return list(abas)


def ler_aba(nome_aba):
    """Retorna (cabecalho, linhas). A PRIMEIRA linha da aba é o cabeçalho."""
    valores = obter_planilha().worksheet(nome_aba).get_all_values()
    if not valores:
        return [], []
    return valores[0], valores[1:]
