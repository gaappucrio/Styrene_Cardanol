# variaveis.py
import numpy as np

class Variaveis:
    """
    Módulo equivalente ao Variaveis.f90 e ModuloExtra.F90
    Armazena o estado global, matrizes de experimentos e dados auxiliares.
    """
    # Dimensões do problema
    Nexp = 0       # Número de Experimentos realizados
    NVent = 0      # Número de variáveis de entrada
    NVsai = 0      # Número de Variáveis de Saída medidas
    Npar = 0       # Número de parâmetros a serem estimados
    NData = 0      # Numero referente aos pontos de integracao

    # Arrays (serão alocados dinamicamente com numpy.zeros na leitura)
    XM = None
    X = None
    Tempo = None
    
    YM = None
    Y = None
    EVY = None
    EVYinv = None
    
    Param = None

    # ---- Equivalente ao ModuloExtra.F90 ----
    mu01 = 0.0
    mu10 = 0.0
    monom1 = 0.0
    monom2 = 0.0
    CCopo = 0.0
    Cmeio = 0.0
    CCopow = 0.0

# Instância global para ser importada por outros arquivos (ex: from variaveis import var)
var = Variaveis()