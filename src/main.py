import subprocess
import shutil
import logging
from typing import List
from pathlib import Path
from config import PASTA_SAIDAS, PASTA_IMAGENS, ARQUIVO_ROTEIRO, PASTA_TEMP_AUDIO

# Importa a função de geração de áudio do novo arquivo
from gerador_audio import gerar_audio
from separar_audio import separar_voz_e_musica
from criador_cena import criar_cena
from logger_config import setup_logger

# Configura o logger para este módulo
logger = setup_logger()

def preparar_ambiente():
    """Verifica se os arquivos e pastas necessários existem."""
    if not ARQUIVO_ROTEIRO.exists():
        logger.error(f"Arquivo de roteiro não encontrado em {ARQUIVO_ROTEIRO}")
        return False
    if not PASTA_IMAGENS.exists():
        logger.error(f"Pasta de imagens não encontrada em {PASTA_IMAGENS}")
        return False
    return True

def ler_roteiro() -> List[str]:
    """Lê o arquivo de roteiro e retorna uma lista de linhas."""
    with open(ARQUIVO_ROTEIRO, 'r', encoding='utf-8') as f:
        return [linha.strip() for linha in f if linha.strip()]

def gerar_audios_roteiro(linhas_roteiro: List[str], caminho_voz_referencia_limpa: str) -> List[str]:
    """
    Gera todos os arquivos de áudio para o roteiro.
    Retorna uma lista com os caminhos dos arquivos de áudio gerados.
    """
    audios_paths = []
    logger.info("--- Gerando todos os áudios do roteiro ---")
    for i, texto_linha in enumerate(linhas_roteiro):
        indice_cena = i + 1
        try:
            caminho_audio = gerar_audio(texto_linha, indice_cena, caminho_voz_referencia_limpa)
            audios_paths.append(caminho_audio)
        except RuntimeError as e:
            logger.error(f"Erro ao gerar áudio para a linha {indice_cena}: {e}")
            # Se um áudio falhar, adiciona um placeholder ou lida com o erro conforme a necessidade
            audios_paths.append(None) # Adiciona None para manter o alinhamento com as cenas
        except Exception as e:
            logger.critical(f"Ocorreu um erro inesperado ao gerar áudio para a linha {indice_cena}: {e}")
            audios_paths.append(None)
    return audios_paths

def processar_cenas(linhas_roteiro: List[str], audios_paths: List[str]) -> List[Path]:
    """Processa cada cena do roteiro e retorna os caminhos dos vídeos gerados."""
    cenas_paths = []
    for i, texto_linha in enumerate(linhas_roteiro):
        indice_cena = i + 1
        logger.info(f"--- Processando Cena {indice_cena} ---")
        
        caminho_imagem = PASTA_IMAGENS / f"{indice_cena}.png"
        caminho_audio = audios_paths[i] # Pega o áudio pré-gerado

        if not caminho_imagem.exists():
            logger.warning(f"Imagem {caminho_imagem} não encontrada. Pulando cena {indice_cena}.")
            continue
        if not caminho_audio or not Path(caminho_audio).exists():
            logger.warning(f"Áudio para a cena {indice_cena} não encontrado ou falhou na geração. Pulando cena.")
            continue

        try:
            cena = criar_cena(str(caminho_imagem), caminho_audio)
            if cena:
                temp_video_path = PASTA_TEMP_AUDIO / f"temp_video_{indice_cena}.mp4"
                cena.write_videofile(str(temp_video_path), codec="libx264", audio_codec="aac", fps=24, logger=None)
                cenas_paths.append(temp_video_path)
                cena.close()
        except RuntimeError as e:
            logger.error(f"Erro ao processar a cena {indice_cena}: {e}")
        except Exception as e:
            logger.critical(f"Ocorreu um erro inesperado na cena {indice_cena}: {e}")
    return cenas_paths

def montar_video_final(cenas_paths: List[Path]):
    """Monta o vídeo final a partir dos clipes de cena usando FFmpeg."""
    logger.info("--- Montando o vídeo final com FFmpeg ---")

    lista_videos_path = PASTA_TEMP_AUDIO / "lista_para_concatenar.txt"
    with open(lista_videos_path, 'w') as f:
        for path in cenas_paths:
            f.write(f"file '{path.resolve()}'\n")

    caminho_saida = PASTA_SAIDAS / "video_final.mp4"
    if caminho_saida.exists():
        caminho_saida.unlink()

    comando_ffmpeg = [
        'ffmpeg',
        '-f', 'concat',
        '-safe', '0',
        '-i', str(lista_videos_path),
        '-c', 'copy',
        str(caminho_saida)
    ]

    try:
        resultado = subprocess.run(comando_ffmpeg, check=True, capture_output=True, text=True)
        logger.info("FFmpeg executado com sucesso.")
        logger.debug(f"FFmpeg stdout: {resultado.stdout}")
        logger.debug(f"FFmpeg stderr: {resultado.stderr}")
        logger.info(f"Vídeo final salvo com sucesso em: {caminho_saida}")
    except subprocess.CalledProcessError as e:
        logger.error("Ocorreu um erro ao executar o FFmpeg.")
        logger.error(f"Comando: {' '.join(e.cmd)}")
        logger.error(f"Código de saída: {e.returncode}")
        logger.error(f"Saída padrão (stdout):\n{e.stdout}")
        logger.error(f"Erro padrão (stderr):\n{e.stderr}")
    except FileNotFoundError:
        logger.critical("Comando 'ffmpeg' não encontrado. Verifique se o FFmpeg está instalado e no PATH do sistema.")

def limpar_arquivos_temporarios():
    """Remove a pasta de arquivos temporários."""
    if PASTA_TEMP_AUDIO.exists():
        logger.info("--- Limpando arquivos temporários (áudio e vídeo) ---")
        shutil.rmtree(PASTA_TEMP_AUDIO)

# --- Lógica Principal ---
def main():
    """
    Orquestra a criação do vídeo completo.
    """
    logger.info("--- Iniciando a criação do vídeo Manhwa ---")

    if not preparar_ambiente():
        return

    caminho_voz_referencia_limpa = separar_voz_e_musica()
    if not caminho_voz_referencia_limpa:
        logger.error("Não foi possível separar a voz da música. Abortando.")
        return

    linhas_roteiro = ler_roteiro()
    logger.info(f"Roteiro com {len(linhas_roteiro)} linhas carregado.")

    # Gerar todos os áudios primeiro
    audios_paths = gerar_audios_roteiro(linhas_roteiro, caminho_voz_referencia_limpa)
    if not audios_paths or all(ap is None for ap in audios_paths):
        logger.warning("Nenhum áudio foi gerado. Verifique o roteiro e a configuração de áudio.")
        return

    # Processar as cenas usando os áudios gerados
    cenas_paths = processar_cenas(linhas_roteiro, audios_paths)

    if not cenas_paths:
        logger.warning("Nenhuma cena foi criada. Verifique o roteiro e as imagens.")
    else:
        montar_video_final(cenas_paths)
    
    limpar_arquivos_temporarios()

    logger.info("--- Processo Concluído ---")

if __name__ == "__main__":
    main()
