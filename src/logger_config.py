import logging
import sys

def setup_logger():
    """
    Configura um logger centralizado para o projeto.

    Este logger envia mensagens para a saída padrão (console) com um formato
    consistente que inclui o timestamp, o nível da mensagem, o nome do logger
    e a mensagem em si.

    O nível de logging pode ser facilmente ajustado aqui para controlar a
    verbosidade da saída em todo o aplicativo.
    """
    # Define o formato da mensagem de log
    log_format = logging.Formatter(
        '%(asctime)s - %(levelname)s - [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Configura um handler para enviar logs para o console
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(log_format)

    # Obtém o logger raiz e define seu nível e handler
    # O nível pode ser logging.DEBUG, logging.INFO, logging.WARNING, etc.
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)  # Define o nível de log mais baixo para capturar tudo

    # Evita adicionar handlers duplicados se a função for chamada várias vezes
    if not logger.handlers:
        logger.addHandler(handler)

    return logger

# Cria uma instância única do logger para ser importada por outros módulos
logger = setup_logger()
