### Plano de Ação: Manhwa Video Creator

**Fase 1: Configuração do Ambiente e Estrutura do Projeto**

O objetivo desta fase é preparar um ambiente de desenvolvimento isolado com todas as ferramentas necessárias e criar a estrutura de pastas e arquivos para o projeto.

*   **Tópico 1.1: Criação do Ambiente com `nix-shell`**
    *   **Ação:** Criar um arquivo `shell.nix` na raiz do projeto. Este arquivo irá definir um ambiente que contém:
        *   `python3`: A linguagem de programação.
        *   `ffmpeg`: Dependência de sistema crucial para o `MoviePy` manipular vídeo e áudio.
        *   Bibliotecas Python: `moviepy`, `tts`, e `Pillow`, gerenciadas pelo Nix para evitar a necessidade de `pip`.
    *   **Resultado:** Um ambiente 100% contido. Para ativá-lo, você só precisará executar o comando `nix-shell`.

*   **Tópico 1.2: Estruturação dos Diretórios e Arquivos**
    *   **Ação:** Gerar a seguinte estrutura dentro do diretório `ManhwaVideoApp`:
        ```
        /ManhwaVideoApp/
        ├── shell.nix            # Arquivo de configuração do ambiente
        ├── main.py              # Script principal (inicialmente vazio)
        ├── entradas/
        │   ├── roteiro.txt      # Arquivo de exemplo para o roteiro
        │   └── imagens/         # Pasta para você colocar as imagens
        └── saidas/              # Pasta onde o vídeo final será salvo
        ```
    *   **Resultado:** Um projeto organizado e pronto para receber o código.

**Fase 2: Implementação do Script (`main.py`) - Lógica Central**

Nesta fase, vamos escrever o código Python que faz o trabalho pesado, focando em criar uma única "cena" (imagem + áudio + efeitos) perfeitamente.

*   **Tópico 2.1: Configurações Iniciais e Constantes**
    *   **Ação:** No `main.py`, importar as bibliotecas e definir constantes globais para fácil modificação, como `RESOLUCAO_VIDEO`, `DURACAO_FADE`, `ZOOM_INICIAL`, `ZOOM_FINAL`, etc.

*   **Tópico 2.2: Função de Geração de Áudio**
    *   **Ação:** Criar uma função que recebe um texto e um número de linha, usa `gTTS` para salvar um arquivo de áudio temporário (ex: `temp_audio_14.mp3`) e retorna o caminho do arquivo.

*   **Tópico 2.3: Função de Criação de Cena (`criar_cena`)**
    *   **Ação:** Esta será a função mais importante. Ela receberá o caminho da imagem, o caminho do áudio e a duração. Seus passos internos serão:
        1.  Carregar o clipe de áudio para obter sua duração exata.
        2.  **Criar Trilha de Fundo:** Carregar a imagem, redimensionar para a resolução do vídeo, aplicar o efeito de blur e os efeitos de `fadein`/`fadeout`.
        3.  **Criar Trilha da Frente:** Carregar a mesma imagem, aplicar o efeito de zoom suave (expansão) e os mesmos `fadein`/`fadeout`.
        4.  **Compor a Cena:** Usar `CompositeVideoClip` para sobrepor a trilha da frente na de fundo.
        5.  Anexar o áudio da narração à cena composta.
    *   **Resultado:** Uma função reutilizável que gera um clipe de vídeo completo para uma linha do roteiro.

**Fase 3: Orquestração e Finalização do Vídeo**

Aqui, vamos juntar tudo: ler o roteiro, gerar todas as cenas e montar o vídeo final.

*   **Tópico 3.1: Loop Principal de Processamento**
    *   **Ação:** O script irá:
        1.  Ler o arquivo `roteiro.txt` linha por linha.
        2.  Para cada linha, chamar a função de geração de áudio.
        3.  Encontrar a imagem correspondente (`1.png`, `2.png`, etc.).
        4.  Chamar a função `criar_cena` com os arquivos corretos.
        5.  Armazenar cada cena pronta em uma lista.

*   **Tópico 3.2: Montagem e Exportação**
    *   **Ação:** Após o loop, usaremos `concatenate_videoclips` para unir todas as cenas da lista em um único vídeo.
    *   Em seguida, `write_videofile` será chamado para exportar o resultado final para a pasta `saidas/`.

*   **Tópico 3.3: Limpeza**
    *   **Ação:** O script irá deletar os arquivos de áudio temporários que foram criados durante o processo.
