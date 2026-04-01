# gel.py
import numpy as np
from prop_fisicas import massa_especifica
from parametros import ParamModelo

def efgel(temp, phis, phim1, phim2, rpar):
    """
    Cálculo do efeito gel
    Equivalente à SUBROUTINE Efgel em Fortran.
    """
    # Cálculo da conversão e fração volumétrica de polímero
    phip = 1.0 - (phis + phim1 + phim2)
    
    # Chama a função de massa específica
    rho = massa_especifica(temp)
    
    den = phis * rho[0] + phim1 * rho[2] + phim2 * rho[3] + phip * rho[4]
    x = (phip * rho[4]) / den if den > 0 else 0.0

    # Equações da teoria do volume livre (Temperaturas em Kelvin)
    vfm1 = 0.025 + 0.001 * (temp - 185.0)     # Estireno
    vfm2 = vfm1                               # Divinilbenzeno
    vfs  = 0.025 + 0.00079 * (temp - 123.0)   # Etilbenzeno
    vfp  = 0.025 + 0.00048 * (temp - 370.0)   # Poliestireno
    
    vf = (vfm1 * phim1) + (vfm2 * phim2) + (vfs * phis) + (vfp * phip)
    
    # Previne divisão por zero caso o volume inicial seja muito pequeno
    vin_seguro = ParamModelo.Vin if ParamModelo.Vin > 1e-10 else 1.0
    vf0 = ((vfm1 * ParamModelo.Phim1f) + (vfm2 * ParamModelo.Phim2f) + (vfs * ParamModelo.Phisf) + (vfp * ParamModelo.Phipf)) / vin_seguro

    # Proteção contra divisão por zero no volume livre
    vf = max(vf, 1e-8)
    vf0 = max(vf0, 1e-8)

    # Efeito gel para o monômero 1
    gt11 = np.exp(-0.42 * (1.0 / vf - 1.0 / vf0))
    f0 = 1.0
    
    vfcr = 0.036
    if vf < vfcr:
        gp11 = np.exp(-1.7 * (1.0 / vf - 1.0 / vfcr))
    else:
        gp11 = 1.0

    # Efeito gel para o monômero 2
    gp22 = gp11
    gt22 = gt11

    gt12 = (gt11 * gt22) ** 0.5
    gp12 = (gp11 * gp22) ** 0.5

    gp = np.array([gp11, gp22, gp12])
    gt = np.array([gt11, gt22, gt12])

    return gp, gt, f0