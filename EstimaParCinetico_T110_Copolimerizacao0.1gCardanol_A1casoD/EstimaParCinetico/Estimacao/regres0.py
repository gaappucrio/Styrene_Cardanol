# regres0.py
import numpy as np
import sys
from variaveis import var
from calcula import funobj
from derivadas import deriv_p
from limites import limites
from modelo import modelo

def _inverter_seguro(mat, regularizacao=1e-10):
    """
    Inverte a matriz Hessiana com fallback robusto.
    """
    n = mat.shape[0]
    
    # Proteção caso a matriz seja vazia (Npar = 0)
    if n == 0:
        return np.zeros((0, 0))
        
    try:
        cond = np.linalg.cond(mat)
        if cond < 1e12:
            return np.linalg.inv(mat)
    except np.linalg.LinAlgError:
        pass

    diag_max = max(np.max(np.abs(np.diag(mat))), 1e-30)
    lam = regularizacao * diag_max
    try:
        return np.linalg.inv(mat + lam * np.eye(n))
    except np.linalg.LinAlgError:
        pass

    print("  AVISO: Hessiana singular — usando inversão diagonal.")
    t_inv = np.zeros((n, n))
    for i in range(n):
        if mat[i, i] != 0:
            t_inv[i, i] = 1.0 / mat[i, i]
    return t_inv


def regres0(ist, niter, rpd, lb, ftol, altol, plim, drp):
    print("\nIniciando Regressão Gauss-Newton (Estilo Fortran)...")
    
    # ================================================================
    # CORREÇÃO: Pula o Gauss-Newton se não houver parâmetros a estimar
    # ================================================================
    if var.Npar == 0:
        print("  -> AVISO: Npar = 0. Nenhuma otimização necessária.")
        print("  -> Apenas avaliando o modelo para as condições iniciais.")
        fobj, _ = funobj(ist, var.X, var.YM, var.EVYinv, var.Param, modelo)
        # Retorna: 0 iterações, a Função Objetivo, Covariância Vazia e Predição Zerada
        return 0, fobj, np.zeros((0, 0)), np.zeros((var.Nexp, var.NVsai, var.NVsai))
    # ================================================================

    it = 0
    fobj, _ = funobj(ist, var.X, var.YM, var.EVYinv, var.Param, modelo)
    
    while True:
        print(f"Iteracao = {it} | Funcao objetivo = {fobj:.6e}")
        
        dfp = deriv_p(drp)
        
        _, y_calc = funobj(ist, var.X, var.YM, var.EVYinv, var.Param, modelo)
        dyo = y_calc - var.YM
        
        u = np.zeros(var.Npar)
        t_mat = np.zeros((var.Npar, var.Npar))
        
        for k in range(var.Nexp):
            u += np.dot(dfp[k,:,:].T, np.dot(var.EVYinv[k,:,:], dyo[k,:]))
            t_mat += np.dot(dfp[k,:,:].T, np.dot(var.EVYinv[k,:,:], dfp[k,:,:]))
        
        t_inv = _inverter_seguro(t_mat)
        
        del_p = -np.dot(t_inv, u)
        
        dfl = 0.0
        for k in range(var.Nexp):
            fp_lin = np.dot(dfp[k,:,:], del_p)
            dfl += np.dot(dyo[k,:], np.dot(var.EVYinv[k,:,:], fp_lin))
            
        if dfl > 0:
            dfl = -dfl
            del_p = -del_p
            
        print(f"  -> Variacao linear esperada = {dfl:.6e}")
        
        if abs(dfl) < 1e-12:
            if it == 0:
                print("AVISO: Derivadas efetivamente nulas na iteracao 0.")
            else:
                print("Convergência: variação linear desprezível.")
            break

        al = 1.0
        al = limites(var.Npar, plim, var.Param, del_p, rpd, altol, al)
        
        it += 1
        param_n = var.Param + al * del_p
        fobj_n, _ = funobj(ist, var.X, var.YM, var.EVYinv, param_n, modelo)
        
        df = fobj_n - fobj
        if abs(df) / max(fobj_n, 1e-10) < ftol:
            var.Param = param_n
            fobj = fobj_n
            break
            
        contador_bl = 0
        while True:
            if (fobj_n < fobj) and (df - lb*(2.0*al - al*al)*dfl < 0):
                break
            al = al / rpd
            if al < altol:
                print("Erro: Nao eh caracterizada a convergencia para um minimo.")
                sys.exit(1)
            param_n = var.Param + al * del_p
            fobj_n, _ = funobj(ist, var.X, var.YM, var.EVYinv, param_n, modelo)
            df = fobj_n - fobj
            contador_bl += 1
            if contador_bl > 100:
                print("  AVISO: Busca de linha excedeu 100 passos; aceitando passo atual.")
                break

        var.Param = np.copy(param_n)
        fobj = fobj_n
        
        if it >= niter:
            print("Aviso: Numero maximo de iteracoes excedido.")
            break

    t_mat_final = np.zeros((var.Npar, var.Npar))
    dfp = deriv_p(drp)
    for k in range(var.Nexp):
        t_mat_final += np.dot(dfp[k,:,:].T, np.dot(var.EVYinv[k,:,:], dfp[k,:,:]))
    
    t_inv_final = _inverter_seguro(t_mat_final)
        
    pred = np.zeros((var.Nexp, var.NVsai, var.NVsai))
    for k in range(var.Nexp):
        pred[k,:,:] = np.dot(dfp[k,:,:], np.dot(t_inv_final, dfp[k,:,:].T))
        
    return it, fobj, t_inv_final, pred