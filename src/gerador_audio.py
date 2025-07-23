import os

# Constantes específicas da geração de áudio
PASTA_ENTRADAS = "src/entradas"  # Corrigido
PASTA_TEMP_AUDIO = "temp_audio"

def gerar_audio(texto: str, indice: int, caminho_voz_referencia_limpa: str = None) -> str:
    """
    Gera um arquivo de áudio a partir de uma string de texto usando a CLI do CoquiTTS.
    Verifica se o comando foi bem-sucedido e pode usar uma voz de referência.

    Args:
        texto: O conteúdo a ser convertido em áudio.
        indice: O número da linha/cena, usado para nomear o arquivo de forma única.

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
    if caminho_voz_referencia_limpa and os.path.exists(caminho_voz_referencia_limpa):
        print(f"Usando a voz de referência limpa: {caminho_voz_referencia_limpa}")
        comando_tts = f'{comando_base} --speaker_wav {caminho_voz_referencia_limpa} --out_path {caminho_arquivo}'
    else:
        caminho_voz_referencia_original = os.path.join(PASTA_ENTRADAS, "voz_referencia.wav")
        if os.path.exists(caminho_voz_referencia_original):
            print(f"Usando a voz de referência original: {caminho_voz_referencia_original}")
            comando_tts = f'{comando_base} --speaker_wav {caminho_voz_referencia_original} --out_path {caminho_arquivo}'
        else:
            print("Áudio de referência não encontrado. Usando a voz padrão do modelo.")
            comando_tts = f'{comando_base} --out_path {caminho_arquivo}'
    
    # Executa o comando e verifica o código de saída
    resultado = os.system(comando_tts)
    
    if resultado != 0:
        raise RuntimeError(f"Falha ao gerar áudio para a linha {indice}. O comando TTS retornou o código de erro {resultado}.")

    return caminho_arquivo
