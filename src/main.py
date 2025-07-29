import subprocess
import os
import shutil
from config import PASTA_ENTRADAS, PASTA_SAIDAS, PASTA_IMAGENS, ARQUIVO_ROTEIRO, PASTA_TEMP_AUDIO

# Importa a função de geração de áudio do novo arquivo
from gerador_audio import gerar_audio
from separar_audio import separar_voz_e_musica
from criador_cena import criar_cena

# --- Lógica Principal ---

def main():
    """
    Orquestra a criação do vídeo completo.
    """
    print("--- Iniciando a criação do vídeo Manhwa ---")

    # Separa a voz da música na voz de referência
    caminho_voz_referencia_limpa = separar_voz_e_musica()
    if not caminho_voz_referencia_limpa:
        print("Erro: Não foi possível separar a voz da música. Abortando.")
        return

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

    cenas_paths = []
    for i, texto_linha in enumerate(linhas_roteiro):
        print(f"\n[DEBUG-TEXTO | main.py] -> '{texto_linha}'") # LINHA DE DEBUG
        indice_cena = i + 1
        print(f"\n--- Processando Cena {indice_cena} ---")
        
        caminho_imagem = os.path.join(PASTA_IMAGENS, f"{indice_cena}.png")
        if not os.path.exists(caminho_imagem):
            print(f"Aviso: Imagem {caminho_imagem} não encontrada. Pulando cena {indice_cena}.")
            continue

        try:
            print(f"[DEBUG] Gerando áudio para a cena {indice_cena}...")
            caminho_audio = gerar_audio(texto_linha, indice_cena, caminho_voz_referencia_limpa)
            print(f"[DEBUG] Áudio gerado: {caminho_audio}")
            print(f"[DEBUG] Criando clipe de vídeo para a cena {indice_cena}...")
            cena = criar_cena(caminho_imagem, caminho_audio)
            print(f"[DEBUG] Clipe de vídeo criado para a cena {indice_cena}.")
            if cena:
                temp_video_path = os.path.join(PASTA_TEMP_AUDIO, f"temp_video_{indice_cena}.mp4")
                print(f"[DEBUG] Salvando cena {indice_cena} em arquivo temporário: {temp_video_path}")
                cena.write_videofile(temp_video_path, codec="libx264", audio_codec="aac", fps=24)
                print(f"[DEBUG] Cena {indice_cena} salva em arquivo temporário.")
                cenas_paths.append(temp_video_path)
                cena.close() # Libera recursos da cena
        except RuntimeError as e:
            print(f"Erro ao processar a cena {indice_cena}: {e}")
        except Exception as e:
            print(f"Ocorreu um erro inesperado na cena {indice_cena}: {e}")

    if not cenas_paths:
        print("Nenhuma cena foi criada. Verifique o roteiro e as imagens.")
        return

    print("\n--- Montando o vídeo final com FFmpeg ---")

    # 1. Criar um arquivo de texto temporário com a lista de vídeos
    lista_videos_path = os.path.join(PASTA_TEMP_AUDIO, "lista_para_concatenar.txt")
    with open(lista_videos_path, 'w') as f:
        for path in cenas_paths:
            # Adiciona a diretiva 'file' e garante que os caminhos estão corretos para o ffmpeg
            f.write(f"file '{os.path.abspath(path)}'\n")

    print(f"[DEBUG] Lista de vídeos para concatenação criada em: {lista_videos_path}")

    # 2. Montar o comando FFmpeg para concatenar os vídeos
    caminho_saida = os.path.join(PASTA_SAIDAS, "video_final.mp4")
    # Garante que o arquivo de saída não exista para evitar erros do ffmpeg
    if os.path.exists(caminho_saida):
        os.remove(caminho_saida)

    comando_ffmpeg = [
        'ffmpeg',
        '-f', 'concat',      # Formato de entrada: concatenação
        '-safe', '0',        # Permite caminhos de arquivo fora do diretório de trabalho (necessário para caminhos absolutos)
        '-i', lista_videos_path, # Arquivo de entrada com a lista de vídeos
        '-c', 'copy',        # Copia os codecs de vídeo e áudio sem re-codificar (muito rápido e eficiente)
        caminho_saida        # Arquivo de saída
    ]

    print(f"[DEBUG] Executando comando FFmpeg: {' '.join(comando_ffmpeg)}")

    # 3. Executar o comando
    try:
        # Usamos subprocess.run para executar o comando e capturar a saída
        resultado = subprocess.run(comando_ffmpeg, check=True, capture_output=True, text=True)
        print("[SUCCESS] FFmpeg executado com sucesso.")
        print("FFmpeg stdout:", resultado.stdout)
        print("FFmpeg stderr:", resultado.stderr)
        print(f"Vídeo final salvo com sucesso em: {caminho_saida}")
    except subprocess.CalledProcessError as e:
        print("[ERROR] Ocorreu um erro ao executar o FFmpeg.")
        print(f"Comando: {' '.join(e.cmd)}")
        print(f"Código de saída: {e.returncode}")
        print(f"Saída padrão (stdout):\n{e.stdout}")
        print(f"Erro padrão (stderr):\n{e.stderr}")
    except FileNotFoundError:
        print("[ERROR] Comando 'ffmpeg' não encontrado. Verifique se o FFmpeg está instalado e no PATH do sistema.")

    # Limpeza dos arquivos temporários (áudio e vídeo)
    if os.path.exists(PASTA_TEMP_AUDIO):
        print("--- Limpando arquivos temporários (áudio e vídeo) ---")
        shutil.rmtree(PASTA_TEMP_AUDIO)

    print("--- Processo Concluído ---")

if __name__ == "__main__":
    main()