import cv2
import os
import numpy as np
import shutil
import time

# Funções de limpeza
def limpar_pasta(pasta):
    if os.path.exists(pasta):
        for arquivo in os.listdir(pasta):
            caminho_arquivo = os.path.join(pasta, arquivo)
            try:
                if os.path.isfile(caminho_arquivo) or os.path.islink(caminho_arquivo):
                    os.unlink(caminho_arquivo)
                elif os.path.isdir(caminho_arquivo):
                    shutil.rmtree(caminho_arquivo)
            except Exception as e:
                print(f"Erro ao remover {caminho_arquivo}: {e}")
    else:
        # print(f"A pasta {pasta} não existe.") # debug
        pass

# Funções de IO robustas (Unicode safe)
def smart_imread(path, flag=cv2.IMREAD_GRAYSCALE):
    """Lê imagens suportando caminhos com caracteres especiais/unicode."""
    try:
        data = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(data, flag)
        return img
    except Exception as e:
        print(f"Erro ao ler imagem {path}: {e}")
        return None

def smart_imwrite(path, img):
    """Salva imagens suportando caminhos com caracteres especiais/unicode."""
    try:
        # Pega a extensão do path
        ext = os.path.splitext(path)[1]
        ok, buf = cv2.imencode(ext, img)
        if ok:
            with open(path, "wb") as f:
                f.write(buf)
            return True
        return False
    except Exception as e:
        print(f"Erro ao salvar imagem {path}: {e}")
        return False

### Funções auxiliares para processamento de vídeo e imagens
def _get_roi_coords(shape, roiDict):
    """
    Função auxiliar para calcular coordenadas de pixel a partir de porcentagens.
    """
    h, w = shape[:2]
    
    # Extrai porcentagens
    pct_x1 = roiDict.get('x1', 0)
    pct_x2 = roiDict.get('x2', 100)
    pct_y1 = roiDict.get('y1', 0)
    pct_y2 = roiDict.get('y2', 100)

    # Converte para pixels
    x1 = int((pct_x1 / 100.0) * w)
    x2 = int((pct_x2 / 100.0) * w)
    y1 = int((pct_y1 / 100.0) * h)
    y2 = int((pct_y2 / 100.0) * h)

    # Ordena para evitar coordenadas invertidas
    if x1 > x2: x1, x2 = x2, x1
    if y1 > y2: y1, y2 = y2, y1

    # Garantir limites
    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(w, x2)
    y2 = min(h, y2)
    
    return x1, y1, x2, y2

def recortar_roi(img, roiDict):
    """
    img: imagem em escala de cinza (h, w)
    roiDict: {'x1': %, 'x2': %, 'y1': %, 'y2': %}
    Retorna a imagem RECORTADA na região de interesse.
    """

    """
    mudar o morsaDict para ROIdict e adicionar os dados de step para linha neutra
    """ #to-do

    x1, y1, x2, y2 = _get_roi_coords(img.shape, roiDict)

    # Recorta a imagem
    if x2 > x1 and y2 > y1:
        img_recortada = img[y1:y2, x1:x2]
    else:
        # Fallback
        img_recortada = img

    return img_recortada

def gerar_preview(video_path, roiDict):
    """
    Gera um frame de preview com o retângulo ROI desenhado.
    Retorna a imagem RGB com o retângulo vermelho.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        return None

    # Converte para RGB para exibição correta no Tkinter/PIL e para poder desenhar colorido
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Calcula coordenadas
    x1, y1, x2, y2 = _get_roi_coords(img_rgb.shape, roiDict)
    
    # Desenha retângulo vermelho (R, G, B) = (255, 0, 0)
    # Espessura 3 px
    cv2.rectangle(img_rgb, (x1, y1), (x2, y2), (255, 0, 0), 3)
    
    return img_rgb

def extrair_borda_superior(img_edges,
                           min_largura_viga=5,
                           passo_linhas=2):
    """
    img_edges: imagem binária (uint8) com bordas (0 ou 255) da viga
    """
    h, w = img_edges.shape
    pontos_borda = []

    # Percorre colunas (x) para viga horizontal
    for x in range(0, w, passo_linhas):
        coluna = img_edges[:, x]         # coluna x
        ys = np.where(coluna > 0)[0]     # índices das bordas (linhas)

        if ys.size < 1:
            continue  # nenhuma borda encontrada, ignora

        # Pega a primeira borda encontrada (índice 0)
        y_top = ys[0]

        pontos_borda.append([x, y_top])

    # Sem regressão linear, retorna apenas os pontos encontrados
    if len(pontos_borda) > 0:
        pontos_suavizados = np.array(pontos_borda, dtype=np.int32)
    else:
        pontos_suavizados = np.empty((0, 2), dtype=np.int32)

    # Visualização
    img_vis = cv2.cvtColor(img_edges, cv2.COLOR_GRAY2BGR)
    for x, y in pontos_suavizados:
        cv2.circle(img_vis, (int(x), int(y)), 1, (0, 0, 255), -1)

    return pontos_suavizados, img_vis


### Processamento principal OTIMIZADO (Memory-Based)

import data_extraction as de

# Parâmetros do detector (ver data_extraction.EdgeDetector). Os limiares do Canny (50/150,
# razão 1:3 usual) são provisórios até a análise de sensibilidade.
DETECTOR_PADRAO = {'step': 2, 'grad_threshold': 30.0, 'metodo': 'sobel',
                   'canny_baixo': 50.0, 'canny_alto': 150.0}


def processar_frame(img, morsaDict=None, detector=None):
    """
    Processa um único frame: Recorte -> Deteção de borda com precisão sub-pixel.
    Retorna: pontos_borda, imagem_visualizacao
    """
    if morsaDict:
        img = recortar_roi(img, morsaDict)
    detector = detector or de.EdgeDetector(**DETECTOR_PADRAO)
    return detector.detect(img)

def calcular_escala(video_path, escala_dict, pasta_saida=None, frame_idx=0):
    """
    Calcula os milímetros por pixel usando um frame do vídeo e o dicionário de calibração.
    escala_dict: {'x1': %, 'x2': %, 'y1': %, 'y2': %, 'h_mm': float}
    frame_idx: quadro usado (ler_vibracoes passa o primeiro quadro após o corte inicial, para
    não calibrar sobre o cartão/claquete do início dos clipes).
    """
    if not escala_dict or 'h_mm' not in escala_dict:
        return 1.0

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return 1.0
    if frame_idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(frame_idx))

    ret, frame = cap.read()
    cap.release()
    if not ret:
        return 1.0
        
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    img_calib = recortar_roi(gray, escala_dict)
    img_vis = cv2.cvtColor(img_calib, cv2.COLOR_GRAY2BGR)
    
    # Aplicar gradiente vertical para achar as bordas
    grad_abs = np.abs(de.sobel_y_float(img_calib)).astype(np.float64)  # mesmo gradiente do detector (DM-010)
    
    h_img, w_img = img_calib.shape
    alturas_px = []
    
    step = 2
    grad_threshold = 30.0
    
    for x in range(0, w_img, step):
        col_grad = grad_abs[:, x]
        ys = np.where(col_grad > grad_threshold)[0]
        if len(ys) < 2:
            continue
            
        # Pega o primeiro pico (borda superior)
        y_top = -1
        for y in ys:
            if 0 < y < h_img - 1:
                if col_grad[y] >= col_grad[y-1] and col_grad[y] >= col_grad[y+1]:
                    y_top = y
                    break
                    
        # Pega o último pico (borda inferior)
        y_bot = -1
        for y in reversed(ys):
            if 0 < y < h_img - 1:
                if col_grad[y] >= col_grad[y-1] and col_grad[y] >= col_grad[y+1]:
                    y_bot = y
                    break
                    
        if y_top != -1 and y_bot != -1 and y_bot > y_top:
            alturas_px.append(float(y_bot - y_top))
            # Desenha a reta e os pontos na imagem de visualização
            cv2.line(img_vis, (x, y_top), (x, y_bot), (255, 0, 0), 1) # Linha azul
            cv2.circle(img_vis, (x, y_top), 1, (0, 255, 0), -1) # Ponto verde superior
            cv2.circle(img_vis, (x, y_bot), 1, (0, 0, 255), -1) # Ponto vermelho inferior
            
    if pasta_saida:
        caminho_img = os.path.join(pasta_saida, "verificacao_escala.jpg")
        smart_imwrite(caminho_img, img_vis)

    if len(alturas_px) > 0:
        altura_media_px = float(np.mean(alturas_px))
        escala_calculada = escala_dict['h_mm'] / altura_media_px
        print(f"Calibração de Escala: Altura em pixels ({altura_media_px:.2f}px) -> Fator {escala_calculada:.5f} mm/px")
        return escala_calculada
    else:
        print("Calibração de Escala falhou: Não foi possível detectar bordas sup/inf na área escolhida. Fator 1.0")
        return 1.0

def reduzir_resolucao(img, fator):
    """
    Redução digital de resolução (DM-011): reamostra a imagem por 1/fator com cv2.INTER_AREA
    (média das áreas dos pixels, o que um sensor de pixels maiores faria). Devolve
    (imagem_reduzida, fx, fy), com fx = largura_original / largura_nova e fy idem na altura
    (iguais a `fator` quando as dimensões são múltiplas dele). fator = 1 devolve a própria
    imagem, sem cópia (o caminho padrão fica idêntico ao de antes).
    A saída continua em uint8, como a de uma câmera real de 8 bits.
    """
    if fator is None or fator == 1:
        return img, 1.0, 1.0
    if fator < 1:
        raise ValueError("fator de redução deve ser >= 1")
    h, w = img.shape[:2]
    nw = max(1, int(round(w / fator)))
    nh = max(1, int(round(h / fator)))
    red = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
    return red, w / nw, h / nh


def para_pixels_originais(xs, ys, fx, fy):
    """
    Leva coordenadas da imagem reduzida para pixels da imagem original: o centro do pixel i
    reduzido corresponde a (i + 0,5)·f − 0,5 no original. Assim a escala mm/px, a geometria
    (x0) e as chaves das colunas continuam em pixels originais, qualquer que seja o fator.
    """
    if fx == 1.0 and fy == 1.0:
        return xs, ys
    return (xs + 0.5) * fx - 0.5, (ys + 0.5) * fy - 0.5


def _para_json(v):
    """Converte valores do resultado para JSON; arrays grandes viram só a forma (shape)."""
    if isinstance(v, dict):
        return {str(k): _para_json(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_para_json(x) for x in v]
    if isinstance(v, np.ndarray):
        return v.tolist() if v.size <= 64 else {'array_shape': list(v.shape)}
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return v


def _versoes_e_commit():
    import platform, subprocess, sys
    import scipy
    import pandas
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                         cwd=os.path.dirname(os.path.abspath(__file__)),
                                         stderr=subprocess.DEVNULL, text=True).strip()
        sujo = bool(subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"],
                                            cwd=os.path.dirname(os.path.abspath(__file__)),
                                            stderr=subprocess.DEVNULL, text=True).strip())
    except Exception:
        commit, sujo = None, None
    return {
        'commit': commit,
        'codigo_com_alteracoes_nao_commitadas': sujo,
        'python': platform.python_version(),
        'opencv': cv2.__version__, 'numpy': np.__version__,
        'scipy': scipy.__version__, 'pandas': pandas.__version__,
        'maquina': platform.node(), 'sistema': platform.platform(),
    }


def gravar_metadados(resultado, pasta_saida, parametros):
    """
    Grava metadados.json na pasta de saída: parâmetros pedidos, parâmetros efetivos (fps e sua
    fonte, escala, detector, redução), resultados escalares, avisos/erros, tempos, versões das
    bibliotecas e commit do código. Serve para reproduzir e auditar cada execução (rigor §6).
    Arrays grandes (matriz, forma) não entram — estão nos CSV/XLSX.
    """
    import json, datetime
    omitir = {'matriz_deslocamentos', 'forma_modal_mm', 'forma_bruta_mm', 'forma_posicao_x_px',
              'matriz_posicao_x_px'}
    dados = {
        'formato': 'metadados-execucao/1',
        'gerado_em': datetime.datetime.now().isoformat(timespec='seconds'),
        'parametros_pedidos': _para_json(parametros),
        'resultado': _para_json({k: v for k, v in resultado.items() if k not in omitir}),
        'ambiente': _versoes_e_commit(),
    }
    caminho = os.path.join(pasta_saida, "metadados.json")
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    return caminho


def _status_padrao(msg):
    print(msg)


def ler_vibracoes(caminho_video, pasta_saida, taxa_extracao, fps_video, ROI_dict=None, escala_dict=None,
                  segundos_iniciais=0.0, status_cb=None, geometria=None, freq_rede_hz=60.0,
                  intervalo_visualizacao=100, salvar_csv_longo=False, detector=None, fator_reducao=1.0):
    """
    Lê o vídeo frame a frame, processa em memória, acumula a série temporal, exporta CSVs
    e gera os gráficos.

    segundos_iniciais: quantos segundos do início do vídeo descartar antes de começar
    a coletar dados (útil para remover transientes de acomodação ou a mão do operador
    ainda em cena). O frame_idx absoluto é mantido, então o eixo de tempo apenas começa
    deslocado — a FFT/SVD dependem do intervalo de amostragem, não da origem — e o seek
    do "frame de maior deflexão" continua apontando para o frame correto do vídeo.

    status_cb: função chamada com mensagens de status (texto). Padrão: print. A GUI passa
    uma função que agenda a atualização na thread do Tk (nunca chamar o Tk daqui: esta
    função roda numa thread de trabalho).

    geometria: opcional, {'L_mm', 'x0_mm', 'modo'} — geometria real da viga para comparar a
    forma medida com o modo teórico sem parâmetros livres (MAC; exige escala_dict).
    Ver structural_modal_analysis.avaliar_forma_com_geometria.

    detector: dict com parâmetros do detector de borda (sobrepõe DETECTOR_PADRAO): 'metodo'
    ('sobel', 'canny_parabola' ou 'canny'), 'step', 'grad_threshold', 'canny_baixo',
    'canny_alto'. Os parâmetros efetivos vão para resultado['detector'].

    intervalo_visualizacao: grava proc_fNNNNNN.jpg (borda detectada) a cada N frames
    processados; 0 = nenhum. Antes gravava todos (milhares de JPGs, ~9 % do tempo).

    salvar_csv_longo: grava dados_vibracao.csv (uma linha por instante × coluna; ~600 mil
    linhas e ~3,7 s no caso de referência). Desligado por padrão desde 2026-11-28. A matriz
    (matriz_deslocamentos.csv) e o resumo por coluna (resumo_colunas.csv) são sempre gravados.

    freq_rede_hz: frequência da rede elétrica (60 Hz no Brasil), para o diagnóstico de
    cintilação da iluminação (2 × rede).

    fator_reducao: redução digital de resolução (DM-011), ≥ 1. A ROI recortada de cada quadro
    é reduzida por 1/fator (cv2.INTER_AREA) antes da detecção; blur, Sobel e passo entre
    colunas ficam fixos em pixels da imagem reduzida (D-071), como numa câmera de menor
    resolução processada do mesmo jeito. As posições detectadas voltam para pixels originais,
    então a escala (calibrada na resolução original) e a geometria não mudam. 1 = original.

    Retorna um dicionário com os parâmetros efetivos, os resultados numéricos
    (frequência, EVR, R², forma modal, matriz de deslocamentos), os tempos por etapa (s)
    e a lista de erros não fatais (ex.: falha num gráfico).
    """
    status = status_cb or _status_padrao
    tempos = {}
    erros = []
    t_total = time.perf_counter()

    # 1. Preparação
    if not caminho_video:
        raise ValueError("Caminho do vídeo não especificado.")
    fator_reducao = float(fator_reducao or 1.0)
    if fator_reducao < 1:
        raise ValueError("fator_reducao deve ser >= 1 (1 = resolução original).")

    limpar_pasta(pasta_saida)
    os.makedirs(pasta_saida, exist_ok=True)

    cap = cv2.VideoCapture(caminho_video)
    if not cap.isOpened():
        raise IOError(f"Não foi possível abrir o vídeo: {caminho_video}")

    fps_conteiner = cap.get(cv2.CAP_PROP_FPS)
    avisos_iniciais = []
    # FPS real de captura gravado pela câmera (XML da Sony ao lado do vídeo), se houver
    try:
        import inventario_videos as iv
        fps_xml = iv.ler_xml_sony(caminho_video).get('xml_fps_captura')
    except Exception:
        fps_xml = None
    if fps_video > 0:  # entrada manual da UI
        fps = fps_video
        fonte_fps = "manual"
        if fps_xml and abs(fps - fps_xml) / fps_xml > 0.005:
            avisos_iniciais.append(
                f"FPS informado ({fps:g}) difere do registrado pela câmera no XML ({fps_xml:g}).")
    elif fps_xml:
        fps = fps_xml
        fonte_fps = "XML da câmera"
    else:
        fps = fps_conteiner
        fonte_fps = "contêiner"
        if fps <= 0:
            fps = 30.0  # Fallback
            fonte_fps = "padrão (30)"
    if fonte_fps != "contêiner" and fps_conteiner > 0 and abs(fps - fps_conteiner) / fps > 0.005:
        avisos_iniciais.append(
            f"O arquivo declara {fps_conteiner:g} fps, mas foi usado {fps:g} fps ({fonte_fps}).")

    # Quantos frames iniciais descartar (corte dos primeiros segundos)
    frame_inicial = 0
    if segundos_iniciais and segundos_iniciais > 0:
        frame_inicial = int(round(segundos_iniciais * fps))

    t0 = time.perf_counter()
    fator_escala = 1.0
    if escala_dict is not None:
        # calibra no primeiro quadro analisado (antes: sempre o quadro 0, que pode ter o cartão)
        fator_escala = calcular_escala(caminho_video, escala_dict, pasta_saida, frame_idx=frame_inicial)
    tempos['calibracao_escala'] = time.perf_counter() - t0

    # Inicializa o acumulador de dados com a escala encontrada
    extractor = de.VibrationTimeSeries(fps=fps, scale_factor=fator_escala)

    msg_corte = f"\nCorte inicial: {segundos_iniciais:.2f}s ({frame_inicial} frames)" if frame_inicial > 0 else ""
    status(f"Iniciando processamento: {caminho_video}\n@ {fps:.2f} FPS ({fonte_fps})\n"
           f"Escala: {fator_escala:.4f} mm/px{msg_corte}")

    frame_idx = 0
    saved_count = 0
    t_leitura = t_deteccao = t_acumulo = t_jpg = 0.0
    brilho_medio = []  # brilho médio do quadro inteiro, para o diagnóstico de cintilação
    params_detector = dict(DETECTOR_PADRAO, **(detector or {}))
    detector = de.EdgeDetector(**params_detector)
    fx = fy = 1.0
    dim_roi = dim_roi_reduzida = None
    n_deteccoes = 0  # pontos de borda detectados (para a taxa de detecção)

    while True:
        # Frames do corte inicial ou fora da subamostragem: grab() avança sem decodificar
        processar = frame_idx >= frame_inicial and frame_idx % taxa_extracao == 0
        t0 = time.perf_counter()
        if processar:
            ret, frame = cap.read()
        else:
            ret = cap.grab()
        t_leitura += time.perf_counter() - t0
        if not ret:
            break

        if processar:
            t0 = time.perf_counter()
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            brilho_medio.append(cv2.mean(gray)[0])  # = gray.mean() (soma inteira exata), mais rápido
            img_roi = recortar_roi(gray, ROI_dict) if ROI_dict else gray
            if dim_roi is None:
                dim_roi = img_roi.shape[:2]
            img_roi, fx, fy = reduzir_resolucao(img_roi, fator_reducao)
            if dim_roi_reduzida is None:
                dim_roi_reduzida = img_roi.shape[:2]
            xs, ys = detector.detect_arrays(img_roi)
            n_deteccoes += xs.size
            t1 = time.perf_counter()
            t_deteccao += t1 - t0

            extractor.add_frame(frame_idx, para_pixels_originais(xs, ys, fx, fy))
            t2 = time.perf_counter()
            t_acumulo += t2 - t1

            # Imagem de visualização (amostrada)
            if intervalo_visualizacao and saved_count % intervalo_visualizacao == 0:
                caminho_img = os.path.join(pasta_saida, f"proc_f{frame_idx:06d}.jpg")
                smart_imwrite(caminho_img, detector.visualizar(img_roi, xs, ys))
            t_jpg += time.perf_counter() - t2

            saved_count += 1

        frame_idx += 1

    cap.release()
    tempos.update(leitura_video=t_leitura, deteccao_borda=t_deteccao,
                  acumulo_serie=t_acumulo, jpg_visualizacao=t_jpg)

    # 2. Exportar Dados
    t0 = time.perf_counter()
    df = extractor.to_dataframe()  # monta a série uma vez (fica em cache)
    tempos['serie_dataframe'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    csv_path = os.path.join(pasta_saida, "dados_vibracao.csv")
    if salvar_csv_longo:
        extractor.save_csv(csv_path)
    extractor.save_resumo_csv(os.path.join(pasta_saida, "resumo_colunas.csv"))
    tempos['csv_longo'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    csv_matrix_path = os.path.join(pasta_saida, "matriz_deslocamentos.csv")
    extractor.save_matrix_csv(csv_matrix_path)
    tempos['csv_matriz'] = time.perf_counter() - t0

    resultado = {
        'video': caminho_video,
        'fps': float(fps),
        'fonte_fps': fonte_fps,
        'fps_conteiner': float(fps_conteiner),
        'fps_xml_camera': float(fps_xml) if fps_xml else None,
        'taxa_extracao': int(taxa_extracao),
        'segundos_iniciais': float(segundos_iniciais or 0.0),
        'roi': dict(ROI_dict) if ROI_dict else None,
        'escala': dict(escala_dict) if escala_dict else None,
        'fator_escala_mm_px': float(fator_escala),
        'detector': detector.parametros(),
        'fator_reducao': fator_reducao,
        'fator_reducao_efetivo': [float(fx), float(fy)],
        'roi_px': [int(dim_roi[1]), int(dim_roi[0])] if dim_roi else None,
        'roi_px_reduzida': [int(dim_roi_reduzida[1]), int(dim_roi_reduzida[0])] if dim_roi_reduzida else None,
        # fração das colunas amostradas (a cada `step` px da imagem reduzida) com borda detectada
        'taxa_deteccao': (n_deteccoes / (saved_count * len(range(0, dim_roi_reduzida[1], detector.step)))
                          if dim_roi_reduzida and saved_count else None),
        'amplitude_px_reduzida': None,
        'n_frames_processados': int(saved_count),
        'n_colunas': 0,
        'freq_hz': None,
        'evr_pct': None,
        'fs_efetiva_hz': None,
        'delta_f_hz': None,
        'r2': None,
        'mac': None,
        'r2_geometria_fixa': None,
        'geometria': dict(geometria) if geometria else None,
        'freq_hz_metodo_antigo': None,
        'cintilacao': None,
        'forma_modal_mm': None,
        'matriz_deslocamentos': None,
        'tempos_s': tempos,
        'erros': erros,
        'avisos': list(avisos_iniciais),
        'aliasing': None,
    }

    # Diagnóstico de cintilação (DM-008): brilho médio amostrado à taxa efetiva fps/taxa
    import structural_modal_analysis as sma
    try:
        diag = sma.diagnosticar_cintilacao(np.array(brilho_medio), fps / taxa_extracao, freq_rede_hz)
        resultado['cintilacao'] = diag
        if diag['suspeita']:
            resultado['avisos'].append(
                f"Possível cintilação da iluminação: pico no brilho em {diag['freq_aparente_hz']:.1f} Hz "
                f"(2×{freq_rede_hz:g} Hz da rede, aparente após amostragem), SNR {diag['snr_db']:.0f} dB, "
                f"amplitude {diag['amplitude_pct']:.2f}% do brilho médio.")
    except Exception as e:
        erros.append(f"Diagnóstico de cintilação: {e}")

    # 3. Gerar Gráficos e Salvar Frame de Maior Deflexão
    import data_visualization as dv

    matriz_df = None
    if df.empty:
        erros.append("Nenhuma borda detectada: série temporal vazia (verifique a ROI e o limiar).")
    else:
        matriz_df = df.pivot(index='time_sec', columns='posicao_x_pixels', values='displacement_mm')
        resultado['matriz_deslocamentos'] = matriz_df.to_numpy(dtype=float)
        resultado['n_colunas'] = int(matriz_df.shape[1])
        resultado['matriz_posicao_x_px'] = matriz_df.columns.to_numpy(dtype=float)

    t0 = time.perf_counter()
    try:
        if matriz_df is not None:
            # Instante de maior deformação bruta, apenas para a extração do JPG
            matriz_cheia = matriz_df.interpolate(method='linear', axis=0).bfill(axis=0).ffill(axis=0).fillna(0.0)
            soma_deflexoes = matriz_cheia.abs().sum(axis=1)
            if not soma_deflexoes.empty:
                tempo_max = soma_deflexoes.idxmax()
                frame_max_idx = int(round(tempo_max * fps))
                cap_max = cv2.VideoCapture(caminho_video)
                cap_max.set(cv2.CAP_PROP_POS_FRAMES, frame_max_idx)
                ret_max, frame_raw = cap_max.read()
                if ret_max:
                    gray_raw = cv2.cvtColor(frame_raw, cv2.COLOR_BGR2GRAY)
                    pts_max, img_vis_max = processar_frame(gray_raw, ROI_dict, detector)
                    caminho_max = os.path.join(pasta_saida, "frame_maior_deflexao.jpg")
                    smart_imwrite(caminho_max, img_vis_max)
                    print(f"Frame de maior deflexão visual ({frame_max_idx} - {tempo_max:.3f}s) salvo separadamente.")
                cap_max.release()
    except Exception as e:
        erros.append(f"Frame de maior deflexão: {e}")
    tempos['frame_maior_deflexao'] = time.perf_counter() - t0

    # Cada gráfico isolado: a falha de um não impede os outros, e todas são reportadas (B-13)
    video_name = os.path.basename(caminho_video)
    t0 = time.perf_counter()
    try:
        dv.plot_data_integrity(df, pasta_saida)
    except Exception as e:
        erros.append(f"Gráfico de integridade: {e}")
    tempos['grafico_integridade'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    try:
        info_fft = {}
        resultado['freq_hz'] = dv.plot_natural_frequency(df, fps, pasta_saida, video_name, info_fft)
        resultado['evr_pct'] = info_fft.get('evr_pct')
        resultado['fs_efetiva_hz'] = info_fft.get('fs_efetiva_hz')
        resultado['delta_f_hz'] = info_fft.get('delta_f_hz')
        resultado['freq_hz_metodo_antigo'] = info_fft.get('freq_hz_metodo_antigo')
        if resultado['freq_hz'] and resultado['fs_efetiva_hz']:
            alias = sma.prever_aliasing(resultado['freq_hz'], resultado['fs_efetiva_hz'])
            resultado['aliasing'] = alias
            if alias['aviso']:
                resultado['avisos'].append(alias['aviso'])
    except Exception as e:
        erros.append(f"Frequência natural (FFT): {e}")
    tempos['fft'] = time.perf_counter() - t0

    t0 = time.perf_counter()
    try:
        if geometria and escala_dict is None:
            resultado['avisos'].append("Geometria informada sem calibração de escala: MAC não calculado.")
        forma = dv.plot_modal_shape(df, pasta_saida, video_name,
                                    geometria=geometria if escala_dict is not None else None,
                                    fator_escala_mm_px=fator_escala)
        if forma is not None:
            resultado['r2'] = forma['r2']
            resultado['forma_modal_mm'] = forma['forma_modal_mm']
            resultado['forma_posicao_x_px'] = np.asarray(forma.get('posicao_x_pixels', []), dtype=float)
            resultado['mac'] = forma.get('mac')
            resultado['r2_geometria_fixa'] = forma.get('r2_geometria_fixa')
            resultado['forma_bruta_mm'] = np.asarray(forma.get('forma_bruta_mm', []), dtype=float)
            fm = resultado['forma_bruta_mm']
            if fm.size and fator_escala > 0:
                # amplitude de pico da forma NÃO suavizada (P95 de |forma|: o máximo de uma forma
                # ruidosa é enviesado para cima), em pixels da imagem efetivamente analisada
                resultado['amplitude_px_reduzida'] = float(np.nanpercentile(np.abs(fm), 95) / fator_escala / fy)
    except Exception as e:
        erros.append(f"Forma modal: {e}")
    tempos['forma_modal'] = time.perf_counter() - t0

    tempos['total'] = time.perf_counter() - t_total

    try:
        resultado['metadados_arquivo'] = gravar_metadados(resultado, pasta_saida, {
            'taxa_extracao': taxa_extracao, 'fps_video_informado': fps_video, 'ROI_dict': ROI_dict,
            'escala_dict': escala_dict, 'segundos_iniciais': segundos_iniciais, 'geometria': geometria,
            'freq_rede_hz': freq_rede_hz, 'intervalo_visualizacao': intervalo_visualizacao,
            'salvar_csv_longo': salvar_csv_longo, 'detector': params_detector,
            'fator_reducao': fator_reducao})
    except Exception as e:
        erros.append(f"metadados.json: {e}")

    for aviso in resultado['avisos']:
        print(f"AVISO: {aviso}")
    for err in erros:
        print(f"ERRO: {err}")
    print(f"Processamento concluído. {saved_count} frames processados.")
    print(f"Dados salvos em: {csv_path}")
    return resultado
