"""
Módulo de configuração de logging para a aplicação.
Este módulo define uma função `get_logger` que configura e retorna um logger personalizado para ser utilizado em toda a aplicação. O logger é configurado para exibir mensagens no console com um formato específico, facilitando a identificação de mensagens de log e a depuração da aplicação.

O uso de um logger centralizado permite que todas as partes da aplicação tenham uma maneira consistente de registrar mensagens, erros e informações importantes, melhorando a manutenção e a monitorização da aplicação.
"""
import logging
import sys

def get_logger(name: str) -> logging.Logger: 
    """
    Configura e retorna um logger com o nome especificado.
    O logger é configurado para exibir mensagens no console com um formato específico.
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        """
        Configura o logger apenas se ele ainda não tiver handlers para evitar múltiplas configurações.
        O nível de log é definido como INFO, e o formato inclui a data, o nome do logger, o nível de log e a mensagem.
        """
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger