import os

# --- Configurações Globais ---

RESOLUCAO_VIDEO = (1920, 1080) # (largura, altura) - Formato horizontal
DURACAO_FADE = 0.5 # Fade mais rápido para cenas curtas
ZOOM_INICIAL = 0.8
ZOOM_FINAL = 1.0 # Zoom mais sutil
BLUR_INTENSIDADE = 15
PASTA_ENTRADAS = "src/entradas"
PASTA_SAIDAS = "src/saidas"
PASTA_IMAGENS = os.path.join(PASTA_ENTRADAS, "imagens")
ARQUIVO_ROTEIRO = os.path.join(PASTA_ENTRADAS, "roteiro.txt")
PASTA_TEMP_AUDIO = "temp_audio"
VELOCIDADE_AUDIO = 1.0 # Fator de velocidade do áudio (1.0 = normal, >1.0 = mais rápido, <1.0 = mais lento)
XTTS_CHAR_LIMIT_PT = 200 # Limite de caracteres para o modelo XTTS em português