import os
import sys

import numpy as np
import pandas as pd
import pytest

# Os módulos do app se importam pelo nome; torna app_final/ importável nos testes.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))  # implementacao_referencia


def imagem_borda_sintetica(y_borda, altura=60, largura=40, claro=200.0, escuro=50.0, ruido=0.0, semente=0):
    """
    Imagem em tons de cinza de uma borda horizontal em posição sub-pixel conhecida.

    Convenção: o pixel de índice i cobre o intervalo [i-0.5, i+0.5) (centro em i). Acima da
    borda fica o fundo (claro); abaixo, a viga (escura). A linha que a borda corta recebe a
    média ponderada pela área — o que uma câmera ideal (sem borrão) registraria.
    """
    i = np.arange(altura)[:, None].astype(float)
    frac_claro = np.clip(y_borda - (i - 0.5), 0.0, 1.0)
    coluna = escuro + (claro - escuro) * frac_claro
    img = np.repeat(coluna, largura, axis=1)
    if ruido > 0:
        img = img + np.random.default_rng(semente).normal(0.0, ruido, img.shape)
    return np.clip(np.round(img), 0, 255).astype(np.uint8)


def dataframe_modal_sintetico(freq_hz, fps, taxa=1, n_frames=2000, n_colunas=50, amplitude=2.0):
    """
    DataFrame no formato longo de VibrationTimeSeries.to_dataframe() para uma viga
    biapoiada vibrando no 1º modo: w(x, t) = A·sin(πx/L)·sin(2πft), amostrada a cada
    'taxa' frames de um vídeo a 'fps'.
    """
    frames = np.arange(0, n_frames, taxa)
    t = frames / fps
    x = np.arange(n_colunas) * 2
    L = x.max() + 2
    linhas = []
    for xi in x:
        w = amplitude * np.sin(np.pi * (xi + 1) / L) * np.sin(2 * np.pi * freq_hz * t)
        linhas.append(pd.DataFrame({'time_sec': t, 'posicao_x_pixels': xi, 'displacement_mm': w}))
    return pd.concat(linhas, ignore_index=True)


@pytest.fixture
def borda_sintetica():
    return imagem_borda_sintetica


@pytest.fixture
def df_modal_sintetico():
    return dataframe_modal_sintetico
