{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  # Adicionamos stdenv.cc para garantir que o toolchain C++ esteja disponível
  buildInputs = with pkgs; [
    ffmpeg
    python311
    python311Packages.pip
    python311Packages.virtualenv
    zlib
    stdenv.cc # Pacote que provê o compilador C/C++ e as bibliotecas padrão
  ];

  shellHook = ''
    echo "Ambiente Nix pronto."

    # Exporta LD_LIBRARY_PATH para que as bibliotecas do Nix sejam encontradas
    export LD_LIBRARY_PATH="${pkgs.zlib}/lib:${pkgs.stdenv.cc.cc.lib}/lib:$LD_LIBRARY_PATH"

    echo "Para criar e ativar um ambiente virtual Python (se ainda não o fez):"
    echo "  1. python3.11 -m venv .dev"
    echo "  2. source .dev/bin/activate"
    echo "  3. pip install -r requirements.txt"
    echo "Para executar o script, use o comando: python3 src/main.py"
  '';
}