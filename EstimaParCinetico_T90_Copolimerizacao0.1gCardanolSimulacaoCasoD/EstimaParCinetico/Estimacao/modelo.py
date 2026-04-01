# modelo.py
import numpy as np
from scipy.integrate import solve_ivp
from prop_fisicas import massa_especifica
from res import res
from variaveis import var 
from parametros import ParamModelo

# Contador global de falhas do solver (para diagnóstico)
_solver_falhas = 0

def modelo(var_ent, param):
    """
    Substitui a SUBROUTINE Modelo.
    """
    global _solver_falhas

    p_safe = np.zeros(10)
    if param is not None and len(param) > 0:
        tam = min(len(param), 10)
        p_safe[:tam] = param[:tam]

    temp = 90.0 + 273.15
    
    ParamModelo.CIin = var_ent[0]       
    ParamModelo.Phim1f = var_ent[1]     
    ParamModelo.Phim2f = var_ent[2]     
    ParamModelo.Phisf = 0.0             
    ParamModelo.Phipf = 0.0             
    ParamModelo.Vin = ParamModelo.Phim1f + ParamModelo.Phim2f
    
    y0 = np.zeros(12)
    y0[0] = ParamModelo.Vin
    # CORREÇÃO: guarda contra expoente explosivo (10^p_safe[2] pode explodir se p_safe[2] >> 0)
    exp_ci = np.clip(p_safe[2], -10.0, 10.0)
    y0[1] = ParamModelo.CIin * 0.5 * (10.0 ** exp_ci)
    y0[2] = ParamModelo.Phim1f
    y0[3] = ParamModelo.Phim2f
    y0[4] = 0.0
    y0[5] = 0.0

    t_inicial = 0.0
    t_final = 5.0
    
    # Tenta primeiro com tolerâncias padrão
    sol = None
    for rtol, atol in [(1e-5, 1e-8), (1e-4, 1e-7), (1e-3, 1e-6)]:
        try:
            sol = solve_ivp(
                fun=lambda t, y: res(t, y, p_safe),
                t_span=(t_inicial, t_final),
                y0=y0,
                method='Radau',
                t_eval=var.Tempo,
                rtol=rtol,
                atol=atol,
                max_step=0.1   # evita passos enormes em sistemas rígidos
            )
            if sol.success:
                break
        except Exception as e:
            pass  # tenta próxima tolerância

    if sol is None or not sol.success:
        _solver_falhas += 1
        msg = sol.message if sol is not None else "Exceção no integrador"
        # Imprime apenas a cada 10 falhas para não poluir o terminal
        if _solver_falhas <= 3 or _solver_falhas % 10 == 0:
            print(f"  [DIAGNOSTICO] Solver ODE falhou (total={_solver_falhas}): {msg}")
            print(f"  [DIAGNOSTICO] Params que causaram falha: {param}")
            print(f"  [DIAGNOSTICO] y0 = {y0}")
        return np.ones(var.NVsai) * 1e3

    n_data = len(var.Tempo)
    var_sai = np.zeros(var.NVsai)
    rho = massa_especifica(temp)
    mm1, mm2 = 104.15, 300.0

    ccopow_final = 0.0

    for i in range(n_data):
        y_t = sol.y[:, i]
        
        v_t = y_t[0]
        phim1_t = y_t[2]
        phim2_t = y_t[3]
        phip_t = v_t - (ParamModelo.Phisf + phim1_t + phim2_t)

        den = ParamModelo.Phisf * rho[0] + phim1_t * rho[2] + phim2_t * rho[3] + phip_t * rho[4]
        x_conv = (phip_t * rho[4]) / den if den > 0 else 0.0

        mi00, mi10, mi01, mi11, mi20, mi02 = y_t[6:12]

        soma1, soma2, soma3, soma4, soma5, soma6 = mi10, mi01, mi00, mi20, mi02, mi11

        mn = 0.0
        mw = 0.0
        if soma3 > 0:
            mn = (soma1 * mm1 + soma2 * mm2) / soma3
        if (soma1 * mm1 + soma2 * mm2) > 0:
            mw = (soma4 * (mm1**2) + 2.0 * soma6 * mm1 * mm2 + soma5 * (mm2**2)) / (soma1 * mm1 + soma2 * mm2)

        var_sai[i] = x_conv * 100.0
        
        if x_conv > 0.95 and i > 0:
            var_sai[i + n_data] = var_sai[i - 1 + n_data]
            var_sai[i + 2 * n_data] = var_sai[i - 1 + 2 * n_data]
        else:
            if (i + n_data) < len(var_sai): var_sai[i + n_data] = mn
            if (i + 2 * n_data) < len(var_sai): var_sai[i + 2 * n_data] = mw

        if (mi01 + mi10) > 0:
            ccopo = mi01 / (mi01 + mi10)
            ccopow_final = (ccopo / 104.15) / (1.0 / 302.502 - ccopo * (1.0 / 302.502 - 1.0 / 104.15))

    if (3 * n_data) < len(var_sai):
        var_sai[3 * n_data] = ccopow_final * 100.0

    return var_sai
