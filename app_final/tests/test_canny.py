"""Testes do detector Canny (ADR-003): modos 'canny_parabola' e 'canny'."""
import os

import numpy as np
import pytest

import data_extraction as de


@pytest.mark.parametrize("y_borda", np.round(np.arange(25.0, 26.01, 0.1), 2))
def test_canny_parabola_subpixel(borda_sintetica, y_borda):
    """Medido em 2026-11-28: erro máximo 0,015 px numa borda ideal, como o Sobel (0,000 após DM-010)."""
    xs, ys = de.EdgeDetector(metodo='canny_parabola').detect_arrays(borda_sintetica(y_borda))
    assert xs.size == 20
    assert np.max(np.abs(ys - y_borda)) < 0.03


@pytest.mark.parametrize("y_borda", [25.0, 25.3, 25.5, 25.8])
def test_canny_puro_precisao_de_um_pixel(borda_sintetica, y_borda):
    xs, ys = de.EdgeDetector(metodo='canny').detect_arrays(borda_sintetica(y_borda))
    assert np.all(ys == np.round(ys))           # posições inteiras
    assert np.max(np.abs(ys - y_borda)) <= 0.5 + 1e-9


def test_canny_limiares_controlam_a_deteccao(borda_sintetica):
    """Contraste de 10 níveis: invisível com limiares altos, detectado com baixos."""
    img = borda_sintetica(30.3, claro=110, escuro=100)
    alto = de.EdgeDetector(metodo='canny_parabola', canny_baixo=100, canny_alto=300)
    baixo = de.EdgeDetector(metodo='canny_parabola', canny_baixo=5, canny_alto=15)
    assert alto.detect_arrays(img)[0].size == 0
    assert baixo.detect_arrays(img)[0].size == 20


def test_canny_imagem_uniforme():
    xs, ys = de.EdgeDetector(metodo='canny').detect_arrays(np.full((40, 30), 128, np.uint8))
    assert xs.size == 0 and ys.size == 0


def test_parametros_invalidos():
    with pytest.raises(ValueError):
        de.EdgeDetector(metodo='laplaciano')
    with pytest.raises(ValueError):
        de.EdgeDetector(metodo='canny', canny_baixo=200, canny_alto=100)


def test_parametros_registrados():
    assert de.EdgeDetector().parametros() == {'metodo': 'sobel', 'step': 2, 'grad_threshold': 30.0}
    p = de.EdgeDetector(metodo='canny', step=3, canny_baixo=40, canny_alto=120).parametros()
    assert p == {'metodo': 'canny', 'step': 3, 'canny_baixo': 40, 'canny_alto': 120}


@pytest.mark.lento
def test_canny_parabola_no_video_de_referencia_concorda_com_sobel():
    """No caso de referência, Canny + parábola dá a mesma frequência que o Sobel (± Δf/10)."""
    import regressao as rg
    import tools
    import tempfile
    import shutil
    video = rg.caminho_video_referencia()
    if not os.path.exists(video):
        pytest.skip("vídeo de referência ausente")
    out = os.path.join(tempfile.gettempdir(), "shm_teste_canny")
    try:
        r = tools.ler_vibracoes(video, out, 1, 440.0, rg.CASO_REFERENCIA['roi'], status_cb=lambda m: None,
                                intervalo_visualizacao=0, detector={'metodo': 'canny_parabola'})
    finally:
        shutil.rmtree(out, ignore_errors=True)
    assert r['erros'] == []
    assert r['detector']['metodo'] == 'canny_parabola'
    referencia = 44.76802999417258  # Sobel, tests/referencia_regressao.json
    assert r['freq_hz'] == pytest.approx(referencia, abs=r['delta_f_hz'] / 10)
    assert r['evr_pct'] > 99.0
