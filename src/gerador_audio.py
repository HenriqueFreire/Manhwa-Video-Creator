import re
import logging
from pathlib import Path
from TTS.api import TTS
import torch
import numpy
from pydub import AudioSegment
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import XttsAudioConfig, XttsArgs
from TTS.config.shared_configs import BaseDatasetConfig
from logger_config import setup_logger

# Configura o logger para este módulo
logger = setup_logger()

# Adiciona numpy.core.multiarray.scalar à lista de globais seguras para carregamento de modelos
torch.serialization.add_safe_globals([numpy.core.multiarray.scalar, numpy.dtype, numpy.dtypes.Float64DType, XttsConfig, XttsAudioConfig, BaseDatasetConfig, XttsArgs])

# Constantes específicas da geração de áudio
from config import VELOCIDADE_AUDIO, PASTA_ENTRADAS, PASTA_TEMP_AUDIO, XTTS_CHAR_LIMIT_PT

# Inicializa o modelo TTS uma única vez
# O modelo 'tts_models/pt/cv/vits' é o modelo VITS para português
# O .to("cuda") pode ser removido ou alterado para .to("cpu") se você não tiver GPU
tts_model = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2", progress_bar=False).to("cpu")
logger.debug(f"CoquiTTS model loaded: {tts_model.model_name}")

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
    logger.debug(f"[DEBUG-TEXTO | gerador_audio.py] -> '{texto}'")
    # Garante que a pasta de áudio temporário exista
    PASTA_TEMP_AUDIO.mkdir(exist_ok=True)

    caminho_arquivo = PASTA_TEMP_AUDIO / f"temp_audio_{indice}.wav"
    
    logger.info(f'Gerando áudio para a linha {indice}: "{texto[:30]}..."')

    # --- CONTROLE DA VOZ ---
    speaker_wav_path = None
    if caminho_voz_referencia_limpa and Path(caminho_voz_referencia_limpa).exists():
        logger.debug(f"Usando a voz de referência limpa: {caminho_voz_referencia_limpa}")
        speaker_wav_path = caminho_voz_referencia_limpa
    else:
        caminho_voz_referencia_original = PASTA_ENTRADAS / "voz_referencia.wav"
        if caminho_voz_referencia_original.exists():
            logger.debug(f"Usando a voz de referência original: {caminho_voz_referencia_original}")
            speaker_wav_path = str(caminho_voz_referencia_original)
        else:
            logger.warning("Áudio de referência não encontrado. Usando a voz padrão do modelo.")
            # Para usar a voz padrão, não passamos speaker_wav

    try:
        # Divide o texto em frases usando uma expressão regular mais robusta
        # Esta regex encontra todas as sequências de caracteres que terminam com pontuação (. ! ? …)
        # ou que chegam ao final da string, tratando elipses corretamente.
        sentences = re.findall(r'[^.!?…]+[.!?…]*', texto, re.UNICODE)
        sentences = [s.strip() for s in sentences if s.strip()]

        final_text_segments = []
        current_segment = ""

        for sentence in sentences:
            # Se a frase atual for muito longa, divida-a em pedaços menores
            if len(sentence) > XTTS_CHAR_LIMIT_PT:
                # Adiciona qualquer segmento acumulado antes de processar a frase longa
                if current_segment:
                    final_text_segments.append(current_segment.strip())
                    current_segment = ""
                
                temp_sentence = sentence
                while len(temp_sentence) > 0:
                    if len(temp_sentence) <= XTTS_CHAR_LIMIT_PT:
                        final_text_segments.append(temp_sentence.strip())
                        temp_sentence = ""
                    else:
                        # Encontra um ponto de divisão dentro do limite, preferencialmente em um espaço
                        split_idx = temp_sentence.rfind(' ', 0, XTTS_CHAR_LIMIT_PT)
                        if split_idx == -1 or split_idx == 0: # Sem espaço ou espaço no início, força a divisão
                            split_idx = XTTS_CHAR_LIMIT_PT
                        
                        final_text_segments.append(temp_sentence[:split_idx].strip())
                        temp_sentence = temp_sentence[split_idx:].strip()
            else:
                # Se adicionar a frase atual ao segmento atual exceder o limite
                if len(current_segment) + len(sentence) + (1 if current_segment else 0) > XTTS_CHAR_LIMIT_PT:
                    if current_segment:
                        final_text_segments.append(current_segment.strip())
                    current_segment = sentence + " "
                else:
                    # Adiciona ao segmento atual
                    current_segment += sentence + " "
        
        # Adiciona qualquer segmento restante
        if current_segment:
            final_text_segments.append(current_segment.strip())

        # Filtra quaisquer segmentos vazios que possam ter sido criados
        text_segments = [seg for seg in final_text_segments if seg]

        # Gera áudio para cada segmento e concatena
        combined_audio = None
        for i, segment in enumerate(text_segments):
            if not segment:
                continue
            temp_segment_audio_path = PASTA_TEMP_AUDIO / f"temp_audio_{indice}_part{i}.wav"
            
            if speaker_wav_path:
                tts_model.tts_to_file(
                    text=segment,
                    speaker_wav=speaker_wav_path,
                    language="pt",
                    file_path=str(temp_segment_audio_path)
                )
            else:
                tts_model.tts_to_file(
                    text=segment,
                    language="pt",
                    file_path=str(temp_segment_audio_path)
                )
            
            segment_audio = AudioSegment.from_file(str(temp_segment_audio_path))
            if combined_audio is None:
                combined_audio = segment_audio
            else:
                combined_audio += segment_audio
            temp_segment_audio_path.unlink() # Remove o arquivo de áudio do segmento

        if combined_audio:
            combined_audio.export(str(caminho_arquivo), format="wav")
            logger.info("Geração de áudio concluída com sucesso!")
        else:
            raise RuntimeError("Nenhum áudio foi gerado para o texto.")

        # Ajusta a velocidade do áudio com pydub, preservando o tom
        if VELOCIDADE_AUDIO != 1.0:
            logger.info(f"Ajustando velocidade do áudio para {VELOCIDADE_AUDIO}x com pydub (preservando o tom)...")
            audio = AudioSegment.from_file(str(caminho_arquivo))
            audio_acelerado = audio.speedup(playback_speed=VELOCIDADE_AUDIO)
            audio_acelerado.export(str(caminho_arquivo), format="wav")
            logger.info("Velocidade do áudio ajustada com sucesso!")

    except Exception as e:
        raise RuntimeError(f"Falha ao gerar áudio para a linha {indice} usando a API do CoquiTTS: {e}")

    return str(caminho_arquivo)
