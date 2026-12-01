"""Testes da análise modal (structural_modal_analysis) com sinais de resposta conhecida."""
import numpy as np
import pytest

import structural_modal_analysis as sma


@pytest.mark.parametrize("taxa", [1, 2, 5])
def test_frequencia_correta_com_subamostragem(df_modal_sintetico, taxa):
    """
    Regressão do bug B-11: com taxa_extracao = N, o eixo da FFT deve usar fps/N.
    Antes da correção, a frequência saía multiplicada por N.
    """
    fps, f_real = 440.0, 12.0
    df = df_modal_sintetico(f_real, fps, taxa=taxa, n_frames=4400)
    info = {}
    f_est, freqs, _ = sma.calcular_frequencia_natural(df, fps, info=info)
    assert info['fs_efetiva_hz'] == pytest.approx(fps / taxa)
    assert f_est == pytest.approx(f_real, abs=info['delta_f_hz'])
    assert freqs.max() < fps / taxa / 2


def test_evr_de_um_modo_puro_e_100(df_modal_sintetico):
    info = {}
    sma.calcular_frequencia_natural(df_modal_sintetico(10.0, 440.0), 440.0, info=info)
    assert info['evr_pct'] == pytest.approx(100.0, abs=1e-6)


def test_forma_modal_recupera_seno(df_modal_sintetico):
    """
    A forma extraída pela SVD deve ser proporcional a sin(πx/L), com sinal positivo.
    Usa número inteiro de ciclos (4400 frames a 440 fps, 10 Hz = 100 ciclos): com ciclos
    incompletos a média temporal subtraída não é zero e a amplitude sai enviesada
    (~0,6 % com 45,45 ciclos) — ver docs/rigor_metodologico.md §3.
    """
    df = df_modal_sintetico(10.0, 440.0, amplitude=3.0, n_frames=4400)
    forma = sma.extrair_forma_modal(df)
    x = forma['posicao_x_pixels'].to_numpy(float)
    L = x.max() + 2
    teorica = np.sin(np.pi * (x + 1) / L)
    medida = forma['modal_amplitude_mm'].to_numpy(float)
    correlacao = np.corrcoef(medida, teorica)[0, 1]
    assert abs(correlacao) > 0.9999
    assert medida.max() == pytest.approx(3.0, rel=1e-3)


def test_ajuste_teorico_r2_alto_para_seno(df_modal_sintetico):
    forma = sma.extrair_forma_modal(df_modal_sintetico(10.0, 440.0))  # sem suavização (DM-013)
    _, r2 = sma.ajustar_curva_teorica(forma)
    assert r2 > 0.999


def test_dataframe_vazio():
    import pandas as pd
    f, freqs, esp = sma.calcular_frequencia_natural(pd.DataFrame(), 440.0)
    assert f == 0.0 and len(freqs) == 0 and len(esp) == 0
