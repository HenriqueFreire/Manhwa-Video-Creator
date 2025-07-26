from moviepy import (
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
)
from PIL import Image, ImageFilter
import numpy as np
import os
from config import RESOLUCAO_VIDEO, ZOOM_INICIAL, ZOOM_FINAL, BLUR_INTENSIDADE


def criar_cena(caminho_imagem: str, caminho_audio: str):
    """
    Cria um clipe de vídeo (cena) a partir de uma imagem e um arquivo de áudio.
    """
    try:
        audio_clip = AudioFileClip(caminho_audio)
        duracao_cena = audio_clip.duration
    except Exception as e:
        print(f"Erro ao carregar o áudio {caminho_audio}: {e}")
        return None

    # 1. Fundo com blur
    img_pil = Image.open(caminho_imagem)
    img_pil_blurred = img_pil.filter(ImageFilter.GaussianBlur(BLUR_INTENSIDADE))
    fundo_clip = ImageClip(np.array(img_pil_blurred.convert("RGBA")), duration=duracao_cena)
    fundo_clip = fundo_clip.resized(height=RESOLUCAO_VIDEO[1]).with_position(("center", "center"))
    if fundo_clip.w < RESOLUCAO_VIDEO[0]:
        fundo_clip = fundo_clip.resized(width=RESOLUCAO_VIDEO[0]).with_position(("center", "center"))

    # 2. Imagem principal com altura ajustada e efeito de zoom
    img_pil_principal = Image.open(caminho_imagem)
    # Redimensiona a imagem para ter a mesma altura do vídeo, mantendo a proporção
    ratio = RESOLUCAO_VIDEO[1] / img_pil_principal.height
    nova_largura = int(img_pil_principal.width * ratio)
    img_pil_redimensionada = img_pil_principal.resize((nova_largura, RESOLUCAO_VIDEO[1]), Image.Resampling.LANCZOS)

    imagem_principal_clip = ImageClip(np.array(img_pil_redimensionada.convert("RGBA")), duration=duracao_cena)
    print(f"[DEBUG] Dimensões imagem_principal_clip (inicial): {imagem_principal_clip.size}")

    # Aplica zoom animado usando o método 'resized'
    imagem_principal_clip = imagem_principal_clip.resized(
        lambda t: ZOOM_INICIAL + (ZOOM_FINAL - ZOOM_INICIAL) * (t / duracao_cena)
    ).with_position(("center", "center"))

    # 3. Composição e áudio
    print(f"[DEBUG] Dimensões fundo_clip: {fundo_clip.size}")
    print(f"[DEBUG] Dimensões imagem_principal_clip: {imagem_principal_clip.size}")
    final_clip = CompositeVideoClip([fundo_clip, imagem_principal_clip], size=RESOLUCAO_VIDEO)
    final_clip = final_clip.with_audio(audio_clip)

    return final_clip