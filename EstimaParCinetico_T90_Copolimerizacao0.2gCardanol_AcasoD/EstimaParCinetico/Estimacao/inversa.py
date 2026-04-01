import numpy as np

def inversa(a):
    """
    Substitui a SUBROUTINE Inversa(ND, A, B).
    Realiza a inversão de uma matriz quadrada.
    """
    try:
        # Tenta inverter a matriz usando o método otimizado do NumPy
        b = np.linalg.inv(a)
        return b
    except np.linalg.LinAlgError:
        # Captura o erro caso a matriz seja singular (não inversível)
        print('Possibilidade de matriz NÃO inversível')
        # Em Fortran usava-se PAUSE, no Python podemos parar a execução com um erro
        raise ValueError('A matriz fornecida é singular e não pode ser invertida.')