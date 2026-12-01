"""Testes da redução digital de resolução (DM-011): tools.reduzir_resolucao e para_pixels_originais."""
import cv2
import numpy as np
import pytest

import data_extraction as de
import tools
from conftest import imagem_borda_sintetica


def _borda_borrada(y_borda, sigma=2.0, altura=240, largura=160):
    """Borda ideal + borrão óptico gaussiano (σ em px da resolução original), em uint8."""
    img = imagem_borda_sintetica(y_borda, altura=altura, largura=largura).astype(np.float32)
    return np.clip(np.round(cv2.GaussianBlur(img, (0, 0), sigma)), 0, 255).astype(np.uint8)


def test_fator_1_nao_altera_a_imagem():
    img = _borda_borrada(100.3)
    red, fx, fy = tools.reduzir_resolucao(img, 1)
    assert red is img and fx == fy == 1.0
    xs, ys = np.array([2.0, 4.0]), np.array([10.25, 11.5])
    X, Y = tools.para_pixels_originais(xs, ys, 1.0, 1.0)
    assert X is xs and Y is ys


def test_fator_inteiro_divide_as_dimensoes():
    red, fx, fy = tools.reduzir_resolucao(_borda_borrada(100.0), 4)
    assert red.shape == (60, 40) and red.dtype == np.uint8
    assert fx == fy == 4.0


def test_fator_menor_que_1_e_rejeitado():
    with pytest.raises(ValueError):
        tools.reduzir_resolucao(_borda_borrada(100.0), 0.5)


def test_centro_do_pixel_reduzido():
    """O pixel 0 reduzido por 2 cobre os pixels 0 e 1 originais: centro em 0,5."""
    X, Y = tools.para_pixels_originais(np.array([0.0, 1.0]), np.array([0.0]), 2.0, 2.0)
    assert np.allclose(X, [0.5, 2.5]) and np.allclose(Y, [0.5])


@pytest.mark.parametrize("fator", [2, 3, 4, 8])
def test_posicao_da_borda_preservada(fator):
    """
    Borda borrada (σ = 2 px) em posições subpixel; após reduzir, detectar e voltar para pixels
    originais, a posição deve bater. Erro medido em 2026-11-30: ≤ 0,03 px **da imagem reduzida**
    (0,031 / 0,024 / 0,030 / 0,025 / 0,010 para fator 1 / 2 / 3 / 4 / 8). Tolerância 0,06.
    """
    det = de.EdgeDetector(step=2)
    erros = []
    for yb in np.arange(100.0, 104.0, 0.13):
        red, fx, fy = tools.reduzir_resolucao(_borda_borrada(yb), fator)
        xs, ys = det.detect_arrays(red)
        _, Y = tools.para_pixels_originais(xs, ys, fx, fy)
        erros.append(np.max(np.abs(Y - yb)) / fy)
    assert max(erros) < 0.06


def test_amplitude_de_deslocamento_em_pixels_originais():
    """Uma borda oscilando ±6 px (originais) deve medir ±6 px também com fator 4."""
    det = de.EdgeDetector(step=2)
    t = np.arange(64) / 64
    posicoes = 110.0 + 6.0 * np.sin(2 * np.pi * 3 * t)
    medidas = []
    for yb in posicoes:
        red, fx, fy = tools.reduzir_resolucao(_borda_borrada(yb), 4)
        xs, ys = det.detect_arrays(red)
        medidas.append(np.mean(tools.para_pixels_originais(xs, ys, fx, fy)[1]))
    medidas = np.array(medidas)
    assert np.max(np.abs(medidas - posicoes)) < 0.25  # 0,06 px da imagem reduzida
