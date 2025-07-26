from moviepy import concatenate_videoclips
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

    cenas = []
    for i, texto_linha in enumerate(linhas_roteiro):
        indice_cena = i + 1
        print(f"\n--- Processando Cena {indice_cena} ---")
        
        caminho_imagem = os.path.join(PASTA_IMAGENS, f"{indice_cena}.png")
        if not os.path.exists(caminho_imagem):
            print(f"Aviso: Imagem {caminho_imagem} não encontrada. Pulando cena {indice_cena}.")
            continue

        try:
            caminho_audio = gerar_audio(texto_linha, indice_cena, caminho_voz_referencia_limpa)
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
    video_final = concatenate_videoclips(cenas, method="compose")
    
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