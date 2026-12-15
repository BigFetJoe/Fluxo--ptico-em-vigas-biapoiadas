"""
Inventário de uma pasta de vídeos: metadados do arquivo (OpenCV) e, quando existir, do XML
que câmeras Sony gravam ao lado de cada clipe (C####M01.XML — modelo, codec, resolução e
**fps real de captura**, que pode diferir do fps declarado no MP4).

Uso (de dentro de códigos/app_final):
    python -X utf8 inventario_videos.py "<pasta>" [--csv saida.csv] [--testar-leitura]

--testar-leitura decodifica 30 frames de cada formato distinto e mede o tempo por frame.
--exiftool <exe> lê também os metadados POR FRAME que a Sony grava no MP4 (trilha "rtmd"):
fps de captura, obturador, abertura, ISO, ganho e balanço de branco, e resume a variação ao longo do clipe
(ganho variando = ganho automático ligado). Requer o ExifTool (exiftool.org).
"""
import json
import subprocess
import os
import sys
import time
import argparse
import xml.etree.ElementTree as ET

import cv2
import pandas as pd

NS = {'m': 'urn:schemas-professionalDisc:nonRealTimeMeta:ver.2.20'}
EXT_VIDEO = ('.mp4', '.mov', '.avi', '.mkv', '.mxf', '.m4v')


def _fps_de_texto(valor):
    """'119.88p' -> 119.88; '59.94i' -> 59.94."""
    if not valor:
        return None
    try:
        return float(valor.rstrip('pi'))
    except ValueError:
        return None


def ler_xml_sony(caminho_video):
    """
    Lê o XML 'NonRealTimeMeta' da Sony ao lado do vídeo (C1234.MP4 -> C1234M01.XML).
    Devolve um dict (vazio se não houver XML).
    """
    base, _ = os.path.splitext(caminho_video)
    caminho_xml = base + "M01.XML"
    if not os.path.exists(caminho_xml):
        return {}
    raiz = ET.parse(caminho_xml).getroot()

    def attr(xpath, nome):
        el = raiz.find(xpath, NS)
        return el.get(nome) if el is not None else None

    fps_captura = _fps_de_texto(attr('m:VideoFormat/m:VideoFrame', 'captureFps'))
    fps_formato = _fps_de_texto(attr('m:VideoFormat/m:VideoFrame', 'formatFps'))
    n_frames = attr('m:Duration', 'value')
    return {
        'xml_fabricante': attr('m:Device', 'manufacturer'),
        'xml_modelo': attr('m:Device', 'modelName'),
        'xml_serie': attr('m:Device', 'serialNo'),
        'xml_data_gravacao': attr('m:CreationDate', 'value'),
        'xml_codec': attr('m:VideoFormat/m:VideoFrame', 'videoCodec'),
        'xml_fps_captura': fps_captura,
        'xml_fps_formato': fps_formato,
        'xml_largura': int(attr('m:VideoFormat/m:VideoLayout', 'pixel') or 0) or None,
        'xml_altura': int(attr('m:VideoFormat/m:VideoLayout', 'numOfVerticalLine') or 0) or None,
        'xml_n_frames': int(n_frames) if n_frames else None,
        'xml_duracao_s': (int(n_frames) / fps_captura) if n_frames and fps_captura else None,
        'xml_modo_gravacao': attr('m:RecordingMode', 'type'),
    }


def ler_opencv(caminho_video):
    cap = cv2.VideoCapture(caminho_video)
    if not cap.isOpened():
        return {'cv_abre': False}
    dados = {
        'cv_abre': True,
        'cv_largura': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'cv_altura': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'cv_fps_conteiner': round(cap.get(cv2.CAP_PROP_FPS), 3),
        'cv_n_frames': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
    }
    cap.release()
    return dados


def ler_exiftool_por_frame(caminho_video, exe):
    """
    Resumo dos metadados por frame (Sony rtmd) via ExifTool: valores distintos de obturador,
    abertura, ISO e balanço de branco; mínimo/máximo do ganho e se ele variou no clipe.
    """
    # Argumentos por arquivo UTF-8 (-@): no Windows, caminhos com acento passados pela linha de
    # comando chegam corrompidos ao ExifTool.
    import tempfile
    args = ["-charset", "filename=utf8", "-ee3", "-n", "-j", "-G3",
            "-ExposureTime", "-FNumber", "-ISO", "-MasterGainAdjustment", "-WhiteBalance", "-FrameRate",
            os.path.abspath(caminho_video)]
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".args", delete=False) as f:
        f.write(os.linesep.join(args) + os.linesep)
        arq_args = f.name
    try:
        saida = subprocess.run([exe, "-@", arq_args], capture_output=True, timeout=1800,
                               stdin=subprocess.DEVNULL).stdout
        dados = json.loads(saida.decode("utf-8", errors="replace"))[0]
    except Exception as e:  # sem ExifTool, timeout ou saída inesperada
        return {'exif_erro': str(e)[:120]}
    finally:
        os.remove(arq_args)

    def valores(chave):
        # Com -G3, cada frame vira um grupo ("Doc12:ExposureTime"); junta todos
        out = []
        for k, v in dados.items():
            if k == chave or k.endswith(":" + chave):
                out.extend(v if isinstance(v, list) else [v])
        return out

    def distintos(chave):
        return ";".join(str(x) for x in sorted(set(valores(chave)), key=str))

    ganho = [float(x) for x in valores('MasterGainAdjustment') if isinstance(x, (int, float))]
    exp = valores('ExposureTime')
    # FrameRate da trilha rtmd = fps de CAPTURA. Em câmera lenta (S&Q) difere do fps do contêiner:
    # ex. 239,76 fps capturados e gravados como 59,94 fps. Sem o XML, é a única fonte do fps real.
    fps_rtmd = [float(x) for x in valores('FrameRate') if isinstance(x, (int, float))]
    return {
        'exif_fps_captura': distintos('FrameRate') if fps_rtmd else None,
        'exif_n_amostras': len(exp),
        'exif_obturador_s': distintos('ExposureTime'),
        'exif_abertura_f': distintos('FNumber'),
        'exif_iso': distintos('ISO'),
        'exif_ganho_min_db': min(ganho) if ganho else None,
        'exif_ganho_max_db': max(ganho) if ganho else None,
        'exif_ganho_variou': (max(ganho) - min(ganho) > 0) if ganho else None,
        'exif_balanco_branco': distintos('WhiteBalance'),
    }


def testar_leitura(caminho_video, n=30):
    cap = cv2.VideoCapture(caminho_video)
    t0 = time.perf_counter()
    lidos = 0
    for _ in range(n):
        ok, _f = cap.read()
        if not ok:
            break
        lidos += 1
    dt = time.perf_counter() - t0
    cap.release()
    return lidos, (dt / lidos * 1000) if lidos else None


def inventariar(pasta, testar=False, exiftool=None, padrao=None):
    linhas = []
    formatos_testados = {}
    for nome in sorted(os.listdir(pasta)):
        if not nome.lower().endswith(EXT_VIDEO):
            continue
        if padrao and not __import__('fnmatch').fnmatch(nome, padrao):
            continue
        caminho = os.path.join(pasta, nome)
        linha = {'arquivo': nome, 'tamanho_mb': round(os.path.getsize(caminho) / 1e6, 1)}
        linha.update(ler_xml_sony(caminho))
        linha.update(ler_opencv(caminho))
        if exiftool:
            print(f"ExifTool: {nome}...", file=sys.stderr, flush=True)
            linha.update(ler_exiftool_por_frame(caminho, exiftool))
        if testar:
            chave = (linha.get('xml_codec'), linha.get('cv_largura'), linha.get('cv_altura'))
            if chave not in formatos_testados:
                formatos_testados[chave] = testar_leitura(caminho)
            linha['ms_por_frame_leitura'] = formatos_testados[chave][1]
        linhas.append(linha)
    return pd.DataFrame(linhas)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--csv", help="grava o inventário em CSV (';' e ',')")
    ap.add_argument("--testar-leitura", action="store_true")
    ap.add_argument("--exiftool", help="caminho do executável do ExifTool")
    ap.add_argument("--padrao", help="filtro de nomes, ex.: 'C13*.MP4'")
    args = ap.parse_args()
    df = inventariar(args.pasta, args.testar_leitura, args.exiftool, args.padrao)
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 30)
    print(df.to_string(index=False))
    if args.csv:
        df.to_csv(args.csv, index=False, sep=';', decimal=',')
        print(f"\nInventário gravado em {args.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
