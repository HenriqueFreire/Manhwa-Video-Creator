from pathlib import Path

# --- Configurações de Caminhos (usando pathlib) ---

# Caminho base do projeto (assumindo que a estrutura do projeto não muda)
BASE_DIR = Path(__file__).parent.parent

# Pasta de entradas e saídas
PASTA_ENTRADAS = BASE_DIR / "src" / "entradas"
PASTA_SAIDAS = BASE_DIR / "src" / "saidas"

# Caminhos específicos dentro da pasta de entradas
PASTA_IMAGENS = PASTA_ENTRADAS / "imagens"
ARQUIVO_ROTEIRO = PASTA_ENTRADAS / "roteiro.txt"

# Pasta para arquivos temporários
PASTA_TEMP_AUDIO = BASE_DIR / "temp_audio"


# --- Configurações de Vídeo e Áudio ---

RESOLUCAO_VIDEO = (1920, 1080)  # (largura, altura) - Formato horizontal
DURACAO_FADE = 0.5  # Fade mais rápido para cenas curtas
ZOOM_INICIAL = 0.8
ZOOM_FINAL = 1.0  # Zoom mais sutil
BLUR_INTENSIDADE = 10
VELOCIDADE_AUDIO = 1.0  # Fator de velocidade (1.0 = normal)


# --- Configurações do Modelo TTS ---

XTTS_CHAR_LIMIT_PT = 200  # Limite de caracteres para o modelo XTTS em português
