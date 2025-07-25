import os
import demucs.separate # Importa a função principal do Demucs

PASTA_ENTRADAS = "src/entradas"
PASTA_SAIDAS_DEMUCS = "src/saidas_demucs" # Nova pasta para as saídas do Demucs
ARQUIVO_VOZ_REFERENCIA = os.path.join(PASTA_ENTRADAS, "voz_referencia.wav")

# O Demucs cria uma estrutura de pastas: PASTA_SAIDAS_DEMUCS/htdemucs/nome_do_arquivo/vocals.wav
# O nome_do_arquivo é o nome base do arquivo de entrada (sem extensão)
NOME_BASE_ARQUIVO = os.path.splitext(os.path.basename(ARQUIVO_VOZ_REFERENCIA))[0]
ARQUIVO_VOZ_SEPARADA = os.path.join("separated", "htdemucs", NOME_BASE_ARQUIVO, "vocals.wav")

def separar_voz_e_musica():
    """
    Separa a voz da música no arquivo de voz de referência usando Demucs.
    """
    if not os.path.exists(ARQUIVO_VOZ_REFERENCIA):
        print(f"Erro: Arquivo de voz de referência não encontrado em {ARQUIVO_VOZ_REFERENCIA}")
        return None

    # Não é mais necessário criar PASTA_SAIDAS_DEMUCS aqui, pois o Demucs cria a pasta 'separated'

    print(f"Iniciando separação de voz e música para: {ARQUIVO_VOZ_REFERENCIA}")

    # Argumentos para demucs.separate.main()
    args = [
        ARQUIVO_VOZ_REFERENCIA, # Arquivo de entrada
        # "--mp3", # Removido para gerar WAV em vez de MP3
        "--two-stems", "vocals", # Separar apenas vocais e o resto
        "-n", "htdemucs" # Especifica o modelo htdemucs
    ]

    try:
        # Chama a função principal do Demucs diretamente
        demucs.separate.main(args)
        print("Separação concluída com sucesso!")

        if os.path.exists(ARQUIVO_VOZ_SEPARADA):
            print(f"Voz separada salva em: {ARQUIVO_VOZ_SEPARADA}")
            return ARQUIVO_VOZ_SEPARADA
        else:
            print(f"Aviso: Arquivo de voz separada não encontrado no caminho esperado: {ARQUIVO_VOZ_SEPARADA}")
            print("Verifique a saída do Demucs para o caminho correto.")
            return None

    except Exception as e:
        print(f"Erro ao executar Demucs: {e}")
        return None

if __name__ == "__main__":
    caminho_voz_separada = separar_voz_e_musica()
    if caminho_voz_separada:
        print(f"Processo de separação finalizado. Voz principal em: {caminho_voz_separada}")
    else:
        print("Falha no processo de separação de voz.")
