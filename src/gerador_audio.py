import os
from TTS.api import TTS
import torch
import numpy
from pydub import AudioSegment
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import XttsAudioConfig, XttsArgs
from TTS.config.shared_configs import BaseDatasetConfig

# Adiciona numpy.core.multiarray.scalar à lista de globais seguras para carregamento de modelos
torch.serialization.add_safe_globals([numpy.core.multiarray.scalar, numpy.dtype, numpy.dtypes.Float64DType, XttsConfig, XttsAudioConfig, BaseDatasetConfig, XttsArgs])

# Constantes específicas da geração de áudio
PASTA_TEMP_AUDIO = "temp_audio"
from config import VELOCIDADE_AUDIO, PASTA_ENTRADAS, PASTA_TEMP_AUDIO

# Inicializa o modelo TTS uma única vez
# O modelo 'tts_models/pt/cv/vits' é o modelo VITS para português
# O .to("cuda") pode ser removido ou alterado para .to("cpu") se você não tiver GPU
tts_model = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2", progress_bar=False).to("cpu")
print(f"[DEBUG] CoquiTTS model loaded: {tts_model.model_name}")

def gerar_audio(texto: str, indice: int, caminho_voz_referencia_limpa: str = None) -> str:
    """
    Gera um arquivo de áudio a partir de uma string de texto usando a API do CoquiTTS.
    Verifica se a geração foi bem-sucedida e usa a voz de referência para clonagem.

    Args:
        texto: O conteúdo a ser convertido em áudio.
        indice: O número da linha/cena, usado para nomear o arquivo de forma única.
        caminho_voz_referencia_limpa: Caminho para o arquivo WAV da voz de referência limpa.

    Returns:
        O caminho para o arquivo de áudio WAV gerado.
    
    Raises:
        RuntimeError: Se a geração do áudio falhar.
    """
    # Garante que a pasta de áudio temporário exista
    if not os.path.exists(PASTA_TEMP_AUDIO):
        os.makedirs(PASTA_TEMP_AUDIO)

    caminho_arquivo = os.path.join(PASTA_TEMP_AUDIO, f"temp_audio_{indice}.wav")
    
    print(f'Gerando áudio para a linha {indice}: "{texto[:30]}..."')

    # --- CONTROLE DA VOZ ---
    speaker_wav_path = None
    if caminho_voz_referencia_limpa and os.path.exists(caminho_voz_referencia_limpa):
        print(f"Usando a voz de referência limpa: {caminho_voz_referencia_limpa}")
        speaker_wav_path = caminho_voz_referencia_limpa
    else:
        caminho_voz_referencia_original = os.path.join(PASTA_ENTRADAS, "voz_referencia.wav")
        if os.path.exists(caminho_voz_referencia_original):
            print(f"Usando a voz de referência original: {caminho_voz_referencia_original}")
            speaker_wav_path = caminho_voz_referencia_original
        else:
            print("Áudio de referência não encontrado. Usando a voz padrão do modelo.")
            # Para usar a voz padrão, não passamos speaker_wav

    try:
        if speaker_wav_path:
            tts_model.tts_to_file(
                text=texto,
                speaker_wav=speaker_wav_path,
                language="pt", # Define o idioma para português
                file_path=caminho_arquivo
            )
        else:
            # Se não houver voz de referência, usa a voz padrão do modelo
            tts_model.tts_to_file(
                text=texto,
                language="pt", # Define o idioma para português
                file_path=caminho_arquivo
            )
        print("Geração de áudio concluída com sucesso!")

        # Ajusta a velocidade do áudio com pydub, preservando o tom
        if VELOCIDADE_AUDIO != 1.0:
            print(f"Ajustando velocidade do áudio para {VELOCIDADE_AUDIO}x com pydub (preservando o tom)...")
            audio = AudioSegment.from_file(caminho_arquivo)
            audio_acelerado = audio.speedup(playback_speed=VELOCIDADE_AUDIO)
            audio_acelerado.export(caminho_arquivo, format="wav")
            print("Velocidade do áudio ajustada com sucesso!")

    except Exception as e:
        raise RuntimeError(f"Falha ao gerar áudio para a linha {indice} usando a API do CoquiTTS: {e}")

    return caminho_arquivo
