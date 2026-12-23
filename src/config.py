"""Configuração lida de variáveis de ambiente."""
import os

SOURCE_DATASET = "basedosdados.br_inep_avaliacao_alfabetizacao"


def get_required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Defina a variável de ambiente {name}")
    return value
