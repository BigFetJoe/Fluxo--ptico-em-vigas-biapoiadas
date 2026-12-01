"""
Fase 3 — reprodutibilidade de cada execução: fps pelo XML da câmera, aviso de aliasing e
metadados.json.
"""
import json
import os

import cv2
import numpy as np
import pytest

import structural_modal_analysis as sma
import tools

XML_SONY = """<?xml version="1.0" encoding="UTF-8"?>
<NonRealTimeMeta xmlns="urn:schemas-professionalDisc:nonRealTimeMeta:ver.2.20">
  <Duration value="{n}"/>
  <CreationDate value="2026-07-06T17:29:46-05:00"/>
  <VideoFormat>
    <VideoFrame videoCodec="AVC_3840_2160_HP@L6" captureFps="{fps}p" formatFps="{fps}p"/>
    <VideoLayout pixel="{w}" numOfVerticalLine="{h}" aspectRatio="16:9"/>
  </VideoFormat>
  <Device manufacturer="Sony" modelName="PXW-Z200" serialNo="0"/>
  <RecordingMode type="normal" cacheRec="false"/>
</NonRealTimeMeta>
"""


def _video_sintetico(pasta, nome="C9999.MP4", n=240, fps_conteiner=30.0, f_vib=5.0, fps_real=119.88,
                     com_xml=True):
    """Viga (faixa escura) oscilando a f_vib Hz no tempo real; o contêiner declara outro fps."""
    h, w = 120, 160
    caminho = os.path.join(pasta, nome)
    vw = cv2.VideoWriter(caminho, cv2.VideoWriter_fourcc(*"mp4v"), fps_conteiner, (w, h))
    assert vw.isOpened()
    for k in range(n):
        y = 50 + 4.0 * np.sin(2 * np.pi * f_vib * k / fps_real)
        img = np.full((h, w), 200, np.uint8)
        yi = int(np.floor(y)); frac = y - yi
        img[yi + 1:yi + 20, :] = 40
        img[yi, :] = np.uint8(round(200 - 160 * (1 - frac)))
        vw.write(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR))
    vw.release()
    if com_xml:
        with open(os.path.splitext(caminho)[0] + "M01.XML", "w", encoding="utf-8") as f:
            f.write(XML_SONY.format(n=n, fps=f"{fps_real:.2f}", w=w, h=h))
    return caminho


def test_prever_aliasing_sony_e_basler():
    a = sma.prever_aliasing(20.0, 119.88)
    m2, m3 = a['modos']
    assert a['nyquist_hz'] == pytest.approx(59.94)
    assert m2['dobrado'] and m2['aparente_hz'] == pytest.approx(39.88, abs=0.01)
    # 180 − 119,88 = 60,12 Hz ainda passa do Nyquist e dobra de novo: 2·119,88 − 180 = 59,76 Hz
    assert m3['dobrado'] and m3['aparente_hz'] == pytest.approx(59.76, abs=0.01)
    assert a['aviso'] and 'modo 2' in a['aviso']
    b = sma.prever_aliasing(44.77, 440.0)  # dia 2: modo 2 (~179 Hz) cabe, modo 3 (~403 Hz) dobra
    assert not b['modos'][0]['dobrado'] and b['modos'][1]['dobrado']
    c = sma.prever_aliasing(5.0, 440.0)
    assert c['aviso'] is None


def test_fps_vem_do_xml_da_camera_e_metadados(tmp_path):
    video = _video_sintetico(str(tmp_path))
    saida = str(tmp_path / "saida")
    r = tools.ler_vibracoes(video, saida, 1, 0, {'x1': 0, 'x2': 100, 'y1': 20, 'y2': 80},
                            status_cb=lambda m: None, intervalo_visualizacao=0)
    assert r['erros'] == []
    assert r['fonte_fps'] == "XML da câmera"
    assert r['fps'] == pytest.approx(119.88)
    assert r['fps_xml_camera'] == pytest.approx(119.88)
    assert any("declara 30" in a for a in r['avisos'])
    # Com o fps certo, a frequência sai em Hz reais (5 Hz), não em 30/119,88 disso
    assert r['freq_hz'] == pytest.approx(5.0, abs=r['delta_f_hz'])

    meta = json.load(open(os.path.join(saida, "metadados.json"), encoding="utf-8"))
    assert meta['formato'] == 'metadados-execucao/1'
    assert meta['resultado']['fonte_fps'] == "XML da câmera"
    assert meta['resultado']['detector']['metodo'] == 'sobel'
    assert meta['parametros_pedidos']['fps_video_informado'] == 0
    assert 'opencv' in meta['ambiente'] and 'commit' in meta['ambiente']
    assert 'matriz_deslocamentos' not in meta['resultado']   # arrays grandes ficam nos CSV
    assert meta['resultado']['aliasing']['nyquist_hz'] == pytest.approx(59.94)


def test_fps_manual_divergente_do_xml_gera_aviso(tmp_path):
    video = _video_sintetico(str(tmp_path), n=120)
    r = tools.ler_vibracoes(video, str(tmp_path / "s"), 1, 100.0, {'x1': 0, 'x2': 100, 'y1': 20, 'y2': 80},
                            status_cb=lambda m: None, intervalo_visualizacao=0)
    assert r['fonte_fps'] == "manual"
    assert any("difere do registrado pela câmera" in a for a in r['avisos'])


def test_sem_xml_usa_conteiner(tmp_path):
    video = _video_sintetico(str(tmp_path), n=120, com_xml=False)
    r = tools.ler_vibracoes(video, str(tmp_path / "s"), 1, 0, {'x1': 0, 'x2': 100, 'y1': 20, 'y2': 80},
                            status_cb=lambda m: None, intervalo_visualizacao=0)
    assert r['fonte_fps'] == "contêiner"
    assert r['fps_xml_camera'] is None
