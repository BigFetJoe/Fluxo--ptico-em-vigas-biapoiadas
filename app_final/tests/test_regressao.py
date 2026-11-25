"""
Regressão numérica ponta a ponta (lenta, ~15 s): compara com tests/referencia_regressao.json.
Pulada se o vídeo de referência (fora do repositório) não existir.
Rodar só os rápidos:  pytest -m "not lento"
"""
import os
import json

import pytest

import regressao as rg


@pytest.mark.lento
def test_regressao_caso_referencia():
    if not os.path.exists(rg.caminho_video_referencia()):
        pytest.skip(f"vídeo de referência ausente: {rg.caminho_video_referencia()}")
    resultado = rg.executar_caso()
    assert resultado['erros'] == []
    with open(rg.ARQ_REFERENCIA, encoding="utf-8") as f:
        referencia = json.load(f)
    falhas = rg.comparar(rg.resumo_numerico(resultado), referencia['resultados'])
    assert not falhas, "\n".join(falhas)
