import moviepy.editor as mpy
from PIL import Image, ImageFilter
import os
import shutil
import numpy as np

# Importa a função de geração de áudio do novo arquivo
from gerador_audio import gerar_audio

# --- Configurações Globais ---

RESOLUCAO_VIDEO = (1920, 1080) # (largura, altura) - Formato horizontal
DURACAO_FADE = 0.5 # Fade mais rápido para cenas curtas
ZOOM_INICIAL = 1.0
ZOOM_FINAL = 1.10 # Zoom mais sutil
BLUR_INTENSIDADE = 15
PASTA_ENTRADAS = "src/entradas"  # Corrigido
PASTA_SAIDAS = "src/saidas"      # Corrigido
PASTA_IMAGENS = os.path.join(PASTA_ENTRADAS, "imagens")
ARQUIVO_ROTEIRO = os.path.join(PASTA_ENTRADAS, "roteiro.txt")
PASTA_TEMP_AUDIO = "temp_audio"
COR_FUNDO = (0, 0, 0)

# --- Funções de Criação de Vídeo ---

def criar_cena(caminho_imagem: str, caminho_audio: str):
    """
    Cria um clipe de vídeo (cena) a partir de uma imagem e um arquivo de áudio.
    """
    try:
        audio_clip = mpy.AudioFileClip(caminho_audio)
        duracao_cena = audio_clip.duration
        if duracao_cena < DURACAO_FADE * 2:
            print(f"Aviso: Áudio da cena é muito curto ({duracao_cena:.2f}s). O fade pode não funcionar bem.")
    except Exception as e:
        print(f"Erro ao carregar o áudio {caminho_audio}: {e}")
        return None

    # 1. Fundo com blur
    img_pil = Image.open(caminho_imagem)
    img_pil_blurred = img_pil.filter(ImageFilter.GaussianBlur(BLUR_INTENSIDADE))
    fundo_clip = mpy.ImageClip(np.array(img_pil_blurred), duration=duracao_cena)
    fundo_clip = fundo_clip.resize(height=RESOLUCAO_VIDEO[1]).set_position(("center", "center"))
    if fundo_clip.w < RESOLUCAO_VIDEO[0]:
        fundo_clip = fundo_clip.resize(width=RESOLUCAO_VIDEO[0]).set_position(("center", "center"))

    # 2. Imagem principal com zoom (método simplificado)
    imagem_principal_clip = mpy.ImageClip(caminho_imagem, duration=duracao_cena)
    imagem_principal_clip = imagem_principal_clip.resize(lambda t: ZOOM_INICIAL + (ZOOM_FINAL - ZOOM_INICIAL) * (t / duracao_cena))
    imagem_principal_clip = imagem_principal_clip.set_position(("center", "center"))

    # 3. Composição e áudio
    final_clip = mpy.CompositeVideoClip([fundo_clip, imagem_principal_clip], size=RESOLUCAO_VIDEO, use_bgclip=True)
    final_clip = final_clip.set_audio(audio_clip)
    
    # Aplica fade in/out no clipe final para afetar imagem e som juntos
    final_clip = final_clip.fadein(DURACAO_FADE).fadeout(DURACAO_FADE)

    return final_clip

# --- Lógica Principal ---

def main():
    """
    Orquestra a criação do vídeo completo.
    """
    print("--- Iniciando a criação do vídeo Manhwa ---")

    # Verifica se os arquivos e pastas necessários existem
    if not os.path.exists(ARQUIVO_ROTEIRO):
        print(f"Erro: Arquivo de roteiro não encontrado em {ARQUIVO_ROTEIRO}")
        return
    if not os.path.exists(PASTA_IMAGENS):
        print(f"Erro: Pasta de imagens não encontrada em {PASTA_IMAGENS}")
        return

    # Lê o roteiro
    with open(ARQUIVO_ROTEIRO, 'r', encoding='utf-8') as f:
        linhas_roteiro = [linha.strip() for linha in f if linha.strip()]
    
    print(f"Roteiro com {len(linhas_roteiro)} linhas carregado.")

    cenas = []
    for i, texto_linha in enumerate(linhas_roteiro):
        indice_cena = i + 1
        print(f"\n--- Processando Cena {indice_cena} ---")
        
        caminho_imagem = os.path.join(PASTA_IMAGENS, f"{indice_cena}.png")
        if not os.path.exists(caminho_imagem):
            print(f"Aviso: Imagem {caminho_imagem} não encontrada. Pulando cena {indice_cena}.")
            continue

        try:
            caminho_audio = gerar_audio(texto_linha, indice_cena)
            cena = criar_cena(caminho_imagem, caminho_audio)
            if cena:
                cenas.append(cena)
        except RuntimeError as e:
            print(f"Erro ao processar a cena {indice_cena}: {e}")
        except Exception as e:
            print(f"Ocorreu um erro inesperado na cena {indice_cena}: {e}")

    if not cenas:
        print("Nenhuma cena foi criada. Verifique o roteiro e as imagens.")
        return

    print("\n--- Montando o vídeo final ---")
    video_final = mpy.concatenate_videoclips(cenas, method="compose")
    
    caminho_saida = os.path.join(PASTA_SAIDAS, "video_final.mp4")
    video_final.write_videofile(
        caminho_saida, 
        codec="libx264", 
        audio_codec="aac", 
        fps=24
    )
    print(f"Vídeo final salvo com sucesso em: {caminho_saida}")

    # Limpeza dos arquivos temporários
    if os.path.exists(PASTA_TEMP_AUDIO):
        print("--- Limpando arquivos de áudio temporários ---")
        shutil.rmtree(PASTA_TEMP_AUDIO)

    print("--- Processo Concluído ---")

if __name__ == "__main__":
    main()
