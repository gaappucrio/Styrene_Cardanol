# prop_fisicas.py
import numpy as np

def massa_especifica(temp):
    """
    Subrotina para o calculo de Propriedades Físicas (Massa Específica)
    1 - solvente (etilbenzeno)
    2 - iniciador
    3 - monomero 1 (estireno)
    4 - monomero 2 (divinilbenzeno)
    5 - polimero (poliestireno)
    
    Retorna um array do NumPy de 6 posições (índices 0 a 5).
    """
    # Equações de Oliveira (2012) e outras fontes (T em K)
    rhos  = 1166.0 - 1.359 * temp + 1.81e-3 * (temp**2) - 2.245e-6 * (temp**3)
    rhom1 = 924.0 - 0.928 * (temp - 273.15)
    rhom2 = 925.0  # 914.0
    rhop  = 1080.0 - 0.605 * (temp - 273.15)

    # Em Python os índices começam em 0, então criamos um array de 6 posições
    rho = np.array([rhos, 0.0, rhom1, rhom2, rhop, 0.0], dtype=np.float64)
    
    return rho