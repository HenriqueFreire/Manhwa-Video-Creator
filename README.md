# Manhwa Video Creator: Automação de Criação de Vídeos de Recapitulação

![Banner Placeholder](https://via.placeholder.com/1200x400?text=Manhwa+Video+Creator+Banner)

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MoviePy](https://img.shields.io/badge/MoviePy-FFD700?style=for-the-badge&logo=python&logoColor=black)](https://zulko.github.io/moviepy/)
[![gTTS](https://img.shields.io/badge/gTTS-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://gtts.readthedocs.io/en/latest/)
[![Nix](https://img.shields.io/badge/Nix-5277C3?style=for-the-badge&logo=nixos&logoColor=white)](https://nixos.org/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-007700?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)

## 📖 Índice

- [Manhwa Video Creator: Automação de Criação de Vídeos de Recapitulação](#manhwa-video-creator-automação-de-criação-de-vídeos-de-recapitulação)
  - [📖 Índice](#-índice)
  - [🎯 Sobre o Projeto](#-sobre-o-projeto)
  - [🏁 Status do Projeto](#-status-do-projeto)
  - [✨ Funcionalidades Principais](#-funcionalidades-principais)
  - [📸 Screenshots](#-screenshots)
  - [🛠️ Tecnologias Utilizadas](#️-tecnologias-utilizadas)
  - [🏗️ Estrutura do Projeto](#️-estrutura-do-projeto)
  - [🚀 Como Executar o Projeto](#-como-executar-o-projeto)
    - [Pré-requisitos](#pré-requisitos)
    - [1. Clone o Repositório](#1-clone-o-repositório)
    - [2. Ative o Ambiente Nix](#2-ative-o-ambiente-nix)
    - [3. Prepare as Entradas](#3-prepare-as-entradas)
    - [4. Execute o Script Principal](#4-execute-o-script-principal)
    - [Configuração de Variáveis de Ambiente (Opcional)](#configuração-de-variáveis-de-ambiente-opcional)
  - [🔮 Próximos Passos](#-próximos-passos)
  - [📄 Licença](#-licença)

---

## 🎯 Sobre o Projeto

O **Manhwa Video Creator** é uma aplicação Python projetada para automatizar a criação de vídeos de recapitulação de Manhwas (quadrinhos coreanos). Ele combina imagens estáticas com narração de áudio gerada dinamicamente e efeitos visuais (como zoom e fade) para produzir vídeos envolventes a partir de um roteiro textual e um conjunto de imagens.

O objetivo principal é simplificar e acelerar o processo de produção de conteúdo para plataformas como YouTube ou TikTok, permitindo que criadores de conteúdo transformem rapidamente capítulos de manhwas em resumos em vídeo com narração.

---

## 🏁 Status do Projeto

> **Em Desenvolvimento**

Este projeto encontra-se em fase de protótipo funcional, com a lógica central para geração de cenas e montagem de vídeo implementada. Ele demonstra a viabilidade da automação da criação de vídeos de recapitulação.

---

## ✨ Funcionalidades Principais

-   **Criação de Ambiente Isolado:** Utiliza `nix-shell` para configurar um ambiente de desenvolvimento reprodutível com todas as dependências necessárias (Python, ffmpeg, MoviePy, gTTS, Pillow, etc.).
-   **Geração de Áudio Dinâmica:** Converte texto de um roteiro em arquivos de áudio temporários usando `gTTS` (Google Text-to-Speech) ou outras bibliotecas de TTS configuradas.
-   **Criação de Cenas de Vídeo:** Gera cenas individuais combinando imagens com áudio, aplicando redimensionamento, blur, efeitos de `fadein`/`fadeout` e zoom suave para dar vida às imagens.
-   **Orquestração e Montagem de Vídeo Final:** Concatena múltiplas cenas geradas em um único vídeo final, seguindo a ordem do roteiro.
-   **Limpeza Automática:** Remove arquivos de áudio temporários após a conclusão da geração do vídeo para manter o projeto organizado.

---

## 📸 Demonstração em Vídeo

Embora não haja screenshots estáticas, você pode ver um vídeo gerado pela aplicação(a tumbnail foi feita manualmente):

[![Assista ao vídeo de demonstração](https://img.youtube.com/vi/YHW-4fqBHcw/0.jpg)](https://www.youtube.com/watch?v=YHW-4fqBHcw&t=26s)

---

## 🛠️ Tecnologias Utilizadas

-   **Python 3:** Linguagem de programação principal.
-   **FFmpeg:** Ferramenta essencial para manipulação de vídeo e áudio (gerenciada pelo Nix).
-   **MoviePy:** Biblioteca Python para edição de vídeo programática e composição de clipes.
-   **gTTS (Google Text-to-Speech):** Para geração de áudio a partir de texto.
-   **Pillow:** Biblioteca Python para processamento de imagens.
-   **Numpy:** Biblioteca para computação numérica, utilizada indiretamente por MoviePy.
-   **Protobuf:** Utilizado por algumas dependências.
-   **TTS (Text-to-Speech):** Biblioteca genérica para síntese de voz.
-   **Demucs:** Ferramenta para separação de fontes de áudio (música, voz, etc.).
-   **Transformers:** Biblioteca da Hugging Face para modelos de IA, potencialmente para TTS avançado ou processamento de texto.
-   **Pydub:** Biblioteca para manipulação de áudio.
-   **Nix:** Gerenciador de pacotes para criação de ambientes de desenvolvimento declarativos e reprodutíveis.

---

## 🏗️ Estrutura do Projeto

```
/ManhwaVideoCreator/
├── shell.nix            # Configuração do ambiente Nix
├── main.py              # Script principal do criador de vídeo
├── src/
│   ├── clone_voz.py     # Script para clonagem de voz (se implementado)
│   ├── config.py        # Configurações do projeto
│   ├── criador_cena.py  # Lógica para criar cenas individuais
│   ├── gerador_audio.py # Lógica para gerar áudio a partir de texto
│   ├── logger_config.py # Configuração de logging
│   ├── main.py          # Script principal (orquestrador)
│   ├── separar_audio.py # Script para separar áudio de vídeos
│   ├── __pycache__/     # Cache de módulos Python
│   ├── entradas/
│   │   ├── roteiro.txt  # Arquivo de exemplo para o roteiro do vídeo
│   │   ├── imagens/     # Pasta para as imagens que serão usadas nas cenas
│   │   └── vozes/       # Pasta para amostras de voz para clonagem
│   └── saidas/          # Pasta onde o vídeo final será salvo
```
*Nota: A pasta `entradas/` está localizada dentro de `src/` conforme definido em `src/config.py`.*

---

## 🚀 Como Executar o Projeto

### Pré-requisitos

É necessário ter o [Nix](https://nixos.org/download.html) instalado para carregar o ambiente de desenvolvimento.

### 1. Clone o Repositório

```bash
git clone https://github.com/seu-usuario/ManhwaVideoCreator.git # Substitua pelo seu repositório
cd ManhwaVideoCreator
```

### 2. Ative o Ambiente Nix

Na raiz do projeto, execute o comando para iniciar o shell configurado com todas as dependências:

```bash
nix-shell
```

### 3. Prepare as Entradas

*   **`src/entradas/roteiro.txt`:** Edite este arquivo com o texto que será narrado no vídeo, uma frase por linha.
*   **`src/entradas/imagens/`:** Coloque as imagens que correspondem a cada linha do roteiro nesta pasta. Nomeie as imagens sequencialmente (ex: `1.png`, `2.png`, `3.png`, etc.) para que correspondam às linhas do roteiro.
*   **`src/entradas/vozes/`:** Se o projeto incluir funcionalidade de clonagem de voz, coloque aqui as amostras de áudio para clonagem.

### 4. Execute o Script Principal

Com o ambiente Nix ativo e as entradas preparadas, execute o script principal:

```bash
python src/main.py
```

O vídeo final será salvo na pasta `src/saidas/`.

### Configuração de Variáveis de Ambiente (Opcional)

O arquivo `src/config.py` centraliza as configurações do projeto, incluindo caminhos e parâmetros de vídeo/áudio. Se o projeto precisar de chaves de API para serviços externos (como ElevenLabs, Google Cloud TTS, etc.), você pode:

1.  **Definir diretamente em `src/config.py`:** Descomente e preencha as variáveis como `API_KEY_ELEVENLABS` no próprio arquivo `config.py`.
2.  **Usar um arquivo `.env` (requer `python-dotenv`):** Se preferir manter as chaves fora do código-fonte, instale a biblioteca `python-dotenv` (`pip install python-dotenv`) e adicione o código para carregar as variáveis de um arquivo `.env` em `src/config.py`. Exemplo de `.env` na raiz do projeto:

    ```
    ELEVENLABS_API_KEY=sua_chave_aqui
    # Outras chaves de API...
    ```

    E em `src/config.py`:

    ```python
    from dotenv import load_dotenv
    import os

    load_dotenv() # Carrega as variáveis do .env

    API_KEY_ELEVENLABS = os.getenv("ELEVENLABS_API_KEY")
    # ...
    ```

---

## 🔮 Próximos Passos

Para evoluir este protótipo, as seguintes funcionalidades e melhorias podem ser consideradas:

-   **Integração com APIs de Voz Avançadas:** Implementar suporte para serviços de Text-to-Speech mais sofisticados (ex: ElevenLabs, Google Cloud Text-to-Speech) para vozes mais naturais e expressivas.
-   **Interface Gráfica (GUI) ou Web:** Desenvolver uma interface de usuário para facilitar a interação, o upload de arquivos e a configuração das opções de vídeo.
-   **Detecção Automática de Painéis:** Utilizar técnicas de Visão Computacional para identificar e extrair automaticamente painéis de manhwas de imagens maiores.
-   **Otimização de Performance:** Melhorar a velocidade de processamento de vídeo e áudio, especialmente para vídeos mais longos.
-   **Efeitos Visuais Dinâmicos:** Adicionar mais opções de transições, animações de texto e outros efeitos visuais.

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---