"""Testes do detector de borda sub-pixel (data_extraction.EdgeDetector)."""
import numpy as np
import pytest

import data_extraction as de


@pytest.mark.parametrize("y_borda", np.round(np.arange(25.0, 26.01, 0.1), 2))
def test_precisao_subpixel_borda_ideal(borda_sintetica, y_borda):
    """
    Numa borda ideal (sem ruído nem borrão) o erro deve ficar bem abaixo de 1 px.
    Medido em 2026-11-25: erro máximo de 0,015 px (viés de pixel-locking da parábola +
    arredondamento para uint8). Após DM-010 (blur em float, 2026-11-30): 0,000 px nesta grade
    (≤ 0,003 px em passos de 0,05 px). A tolerância de 0,03 px detecta regressões.
    """
    pontos, _ = de.EdgeDetector(step=2, grad_threshold=30.0).detect(borda_sintetica(y_borda))
    ys = np.array([p[1] for p in pontos])
    assert len(ys) == 20  # largura 40, passo 2
    assert np.max(np.abs(ys - y_borda)) < 0.03


def test_estimativa_monotona(borda_sintetica):
    """A posição estimada deve crescer junto com a posição real (sem saltos de pixel)."""
    reais = np.arange(20.0, 23.0, 0.05)
    estimadas = [np.mean([p[1] for p in de.EdgeDetector().detect(borda_sintetica(y))[0]]) for y in reais]
    assert np.all(np.diff(estimadas) > 0)


def test_imagem_uniforme_nao_tem_borda():
    img = np.full((60, 40), 128, dtype=np.uint8)
    pontos, img_vis = de.EdgeDetector().detect(img)
    assert pontos == []
    assert img_vis.shape == (60, 40, 3)


def test_contraste_abaixo_do_limiar_nao_detecta(borda_sintetica):
    """Contraste de 10 níveis gera gradiente Sobel ~40 antes do blur; com limiar alto, nada."""
    img = borda_sintetica(30.3, claro=110, escuro=100)
    assert de.EdgeDetector(grad_threshold=200.0).detect(img)[0] == []
    assert len(de.EdgeDetector(grad_threshold=5.0).detect(img)[0]) == 20


def test_passo_entre_colunas(borda_sintetica):
    img = borda_sintetica(30.0, largura=40)
    xs = [p[0] for p in de.EdgeDetector(step=5).detect(img)[0]]
    assert xs == [0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0]


def test_ruido_aumenta_dispersao_mas_sem_vies_grande(borda_sintetica):
    """Com ruído gaussiano (σ = 5 níveis), o erro médio continua abaixo de 0,1 px."""
    ys = np.array([p[1] for p in de.EdgeDetector(step=1).detect(borda_sintetica(30.4, largura=200, ruido=5.0))[0]])
    assert abs(ys.mean() - 30.4) < 0.1
    assert ys.std() > 0


def test_serie_temporal_preenche_lacuna_e_remove_media():
    """Um frame sem detecção numa coluna é interpolado; o deslocamento tem média zero."""
    st = de.VibrationTimeSeries(fps=100.0, scale_factor=0.5)
    for k in range(10):
        pontos = [(0.0, 10.0 + k)]
        if k != 4:
            pontos.append((2.0, 20.0 + k))
        st.add_frame(k, pontos)
    df = st.to_dataframe()
    col2 = df[df.posicao_x_pixels == 2].sort_values('time_sec')
    assert col2['y_px'].notna().all()
    assert col2['y_px'].iloc[4] == pytest.approx(24.0, abs=1e-6)
    assert col2['displacement_mm'].mean() == pytest.approx(0.0, abs=1e-9)
    # escala: deslocamento em mm = px × 0,5
    assert col2['displacement_mm'].iloc[-1] == pytest.approx((29.0 - 24.5) * 0.5)
    assert col2['confiabilidade'].iloc[0] == pytest.approx(90.0)
