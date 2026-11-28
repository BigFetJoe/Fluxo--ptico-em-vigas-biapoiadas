"""
Equivalência entre a implementação otimizada (Fase 2) e a original
(tests/implementacao_referencia.py): mesmo detector e mesma série temporal, resultado
idêntico (até o arredondamento de ponto flutuante).
"""
import os

import cv2
import numpy as np
import pandas as pd
import pytest

import data_extraction as de
import implementacao_referencia as ref


def _comparar_deteccao(img, step=2, limiar=30.0):
    novo, vis_novo = de.EdgeDetector(step, limiar).detect(img)
    antigo, vis_antigo = ref.EdgeDetector(step, limiar).detect(img)
    assert len(novo) == len(antigo)
    if novo:
        a, b = np.array(novo), np.array(antigo)
        assert np.array_equal(a[:, 0], b[:, 0])
        assert np.allclose(a[:, 1], b[:, 1], rtol=0, atol=1e-12)
    assert np.array_equal(vis_novo, vis_antigo)


@pytest.mark.parametrize("semente", range(20))
def test_detector_igual_em_imagens_aleatorias(borda_sintetica, semente):
    rng = np.random.default_rng(semente)
    img = borda_sintetica(rng.uniform(5, 50), altura=60, largura=int(rng.integers(10, 80)),
                          ruido=float(rng.uniform(0, 20)), semente=semente)
    _comparar_deteccao(img, step=int(rng.integers(1, 5)), limiar=float(rng.uniform(5, 80)))


def test_detector_igual_em_casos_de_borda():
    # Ruído puro (muitos picos espúrios), bordas na 1ª/última linha, imagem uniforme
    rng = np.random.default_rng(42)
    _comparar_deteccao(rng.integers(0, 256, (40, 50), dtype=np.uint8), limiar=10.0)
    degrau_topo = np.full((30, 20), 50, np.uint8); degrau_topo[0, :] = 250
    _comparar_deteccao(degrau_topo, limiar=5.0)
    degrau_base = np.full((30, 20), 50, np.uint8); degrau_base[-1, :] = 250
    _comparar_deteccao(degrau_base, limiar=5.0)
    _comparar_deteccao(np.full((30, 20), 128, np.uint8))
    rampa = np.tile(np.arange(30, dtype=np.uint8)[:, None] * 8, (1, 20))  # sem máximo local interno
    _comparar_deteccao(rampa, limiar=5.0)


@pytest.mark.lento
def test_detector_igual_em_frames_reais():
    import regressao as rg
    import tools
    video = rg.caminho_video_referencia()
    if not os.path.exists(video):
        pytest.skip("vídeo de referência ausente")
    cap = cv2.VideoCapture(video)
    for i in range(400):
        ok, frame = cap.read()
        if not ok:
            break
        if i % 20:
            continue
        gray = tools.recortar_roi(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), rg.CASO_REFERENCIA['roi'])
        _comparar_deteccao(gray)
    cap.release()


def _serie(classe, frames):
    st = classe(fps=440.0, scale_factor=0.37)
    for k, pontos in frames:
        st.add_frame(k, pontos)
    return st.to_dataframe()


def test_serie_temporal_igual_com_lacunas_e_colunas_tardias():
    rng = np.random.default_rng(7)
    frames = []
    for k in range(0, 300, 3):  # taxa 3, com lacunas aleatórias e uma coluna que só aparece depois
        pontos = []
        for x in range(0, 40, 2):
            if rng.random() < 0.1:
                continue
            if x == 38 and k < 60:
                continue
            pontos.append((float(x), 20 + np.sin(k / 10 + x / 7) + rng.normal(0, 0.05)))
        frames.append((k, pontos))
    novo = _serie(de.VibrationTimeSeries, frames)
    antigo = _serie(ref.VibrationTimeSeries, frames)
    chave = ['posicao_x_pixels', 'time_sec']
    novo = novo.sort_values(chave).reset_index(drop=True)
    antigo = antigo.sort_values(chave).reset_index(drop=True)
    for col in ['time_sec', 'y_px', 'displacement_px', 'displacement_mm', 'posicao_x_pixels',
                'confiabilidade', 'leituras_validas']:
        assert np.allclose(novo[col].to_numpy(float), antigo[col].to_numpy(float), rtol=1e-12, atol=1e-12), col


def test_resumo_colunas_tem_os_frames_invalidos():
    st = de.VibrationTimeSeries(fps=100.0)
    st.add_frame(0, [(0.0, 1.0), (2.0, 1.0)])
    st.add_frame(1, [(0.0, 1.1)])
    st.add_frame(2, [(0.0, 1.2), (2.0, 1.3)])
    resumo = st.resumo_colunas().set_index('posicao_x_pixels')
    assert resumo.loc[2, 'frames_invalidos'] == '[1]'
    assert resumo.loc[2, 'confiabilidade'] == pytest.approx(200 / 3)
    assert resumo.loc[0, 'n_frames_invalidos'] == 0


def test_cache_invalida_ao_adicionar_frame():
    st = de.VibrationTimeSeries(fps=100.0)
    st.add_frame(0, [(0.0, 1.0)])
    assert len(st.to_dataframe()) == 1
    st.add_frame(1, [(0.0, 2.0)])
    assert len(st.to_dataframe()) == 2


def test_add_frame_aceita_arrays():
    st = de.VibrationTimeSeries(fps=100.0)
    st.add_frame(0, (np.array([0.0, 2.0]), np.array([1.0, 3.0])))
    st.add_frame(1, [(0.0, 2.0), (2.0, 4.0)])
    df = st.to_dataframe()
    assert set(df.posicao_x_pixels) == {0, 2}
