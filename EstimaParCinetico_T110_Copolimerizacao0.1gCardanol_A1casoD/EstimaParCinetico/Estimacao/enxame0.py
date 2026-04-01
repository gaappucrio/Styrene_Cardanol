# enxame0.py
import numpy as np
from variaveis import var
from calcula import funobj
from modelo import modelo

def enxame0(ist, reg_conf, niter, npt, c1, c2, wo, wf, plim):
    """
    Minimização da função objetivo usando Enxame de Partículas (PSO).
    Substitui a SUBROUTINE Enxame0.
    """
    print("Iniciando busca global com Enxame de Partículas (PSO)...")
    
    # Inicialização das matrizes de posição e velocidade
    p = np.zeros((npt, var.Npar))
    pvel = np.zeros((npt, var.Npar))
    
    # Sorteia as partículas dentro dos limites
    for i in range(npt):
        for j in range(var.Npar):
            p[i, j] = plim[j, 0] + np.random.rand() * (plim[j, 1] - plim[j, 0])

    ppt = np.copy(p)              # Melhor posição individual
    fpt = np.ones(npt) * 1e30     # Melhor Fobj individual
    potm = np.zeros(var.Npar)     # Melhor posição global
    fotm = 1e30                   # Melhor Fobj global

    for it in range(niter):
        for i in range(npt):
            # Avalia a função objetivo
            f_val, _ = funobj(ist, var.X, var.YM, var.EVYinv, p[i, :], modelo)

            # Atualiza melhor individual
            if f_val < fpt[i]:
                fpt[i] = f_val
                ppt[i, :] = np.copy(p[i, :])

            # Atualiza melhor global
            if f_val < fotm:
                fotm = f_val
                potm = np.copy(p[i, :])

        # Fator de inércia decrescente
        w = wo + (wf - wo) * (it / max(1, niter - 1))

        # Atualiza a velocidade e posição das partículas
        for i in range(npt):
            for j in range(var.Npar):
                r1, r2 = np.random.rand(), np.random.rand()
                pvel[i, j] = (w * pvel[i, j] + 
                              c1 * r1 * (ppt[i, j] - p[i, j]) + 
                              c2 * r2 * (potm[j] - p[i, j]))
                p[i, j] += pvel[i, j]

                # Garante que a partícula não saia da caixa de limites (Plim)
                if p[i, j] < plim[j, 0]: p[i, j] = plim[j, 0]
                if p[i, j] > plim[j, 1]: p[i, j] = plim[j, 1]

        print(f"PSO Iteraçao {it+1:03d} | Melhor Fobj Global = {fotm:.6e}")

    # Retorna o melhor valor e atualiza os parâmetros globais
    var.Param = np.copy(potm)
    return fotm, potm