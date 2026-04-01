# calcula.py
import numpy as np

def funobj(ist, x_matrix, ym_matrix, evyinv_matrix, param, modelo_func):
    nexp = x_matrix.shape[0]
    nvsai = ym_matrix.shape[1]
    y_calc = np.zeros((nexp, nvsai))
    fobj = 0.0
    
    for k in range(nexp):
        var_ent = x_matrix[k, :]
        var_sai = modelo_func(var_ent, param)
        y_calc[k, :] = var_sai
        
        ey = y_calc[k, :] - ym_matrix[k, :]
        
        # Cálculo matricial da Fobj (Equivalente ao seu loop no Calcula.f90)
        # fobj = fobj + ey * EVYinv * ey
        res_parcial = np.dot(ey, np.dot(evyinv_matrix[k, :, :], ey))
        fobj += res_parcial
        
    return fobj, y_calc