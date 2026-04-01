# derivadas.py
import numpy as np
from variaveis import var
from modelo import modelo

def deriv_p(drp):
    dfp = np.zeros((var.Nexp, var.NVsai, var.Npar))
    
    _FALHA_SENTINEL = 1e3  # valor retornado por modelo() quando o solver falha

    for k in range(var.Nexp):
        var_ent = var.X[k, :]
        
        # Calcula o modelo no ponto central uma vez (reutilizado no fallback)
        v_central = modelo(var_ent, var.Param)
        
        for i in range(var.Npar):
            # Perturbação relativa + absoluta (igual ao Fortran original)
            delta_par = drp[i] * abs(var.Param[i]) + drp[i]
            if delta_par < 1e-6:
                delta_par = 1e-6

            # --- Tenta diferença centrada ---
            p_mais = np.copy(var.Param)
            p_mais[i] += delta_par
            v_mais = modelo(var_ent, p_mais)

            p_menos = np.copy(var.Param)
            p_menos[i] -= delta_par
            v_menos = modelo(var_ent, p_menos)

            mais_ok  = not np.any(v_mais  >= _FALHA_SENTINEL * 0.9)
            menos_ok = not np.any(v_menos >= _FALHA_SENTINEL * 0.9)

            if mais_ok and menos_ok:
                # Diferença centrada normal
                dfp[k, :, i] = (v_mais - v_menos) / (2.0 * delta_par)

            elif mais_ok and not menos_ok:
                # Fallback: diferença progressiva (frente)
                print(f"  [DERIVADA] Par {i+1} exp {k+1}: usando diferença progressiva (p_menos falhou)")
                dfp[k, :, i] = (v_mais - v_central) / delta_par

            elif not mais_ok and menos_ok:
                # Fallback: diferença regressiva (trás)
                print(f"  [DERIVADA] Par {i+1} exp {k+1}: usando diferença regressiva (p_mais falhou)")
                dfp[k, :, i] = (v_central - v_menos) / delta_par

            else:
                # Ambos falharam: tenta um passo maior (10x) antes de desistir
                delta_grande = delta_par * 10.0
                p_mais2 = np.copy(var.Param); p_mais2[i] += delta_grande
                p_menos2 = np.copy(var.Param); p_menos2[i] -= delta_grande
                v_mais2  = modelo(var_ent, p_mais2)
                v_menos2 = modelo(var_ent, p_menos2)
                mais2_ok  = not np.any(v_mais2  >= _FALHA_SENTINEL * 0.9)
                menos2_ok = not np.any(v_menos2 >= _FALHA_SENTINEL * 0.9)

                if mais2_ok and menos2_ok:
                    print(f"  [DERIVADA] Par {i+1} exp {k+1}: passo 10x necessário (delta={delta_grande:.2e})")
                    dfp[k, :, i] = (v_mais2 - v_menos2) / (2.0 * delta_grande)
                else:
                    print(f"  [DERIVADA] AVISO: Par {i+1} exp {k+1} — derivada nula (solver falha em todas as perturbações)")
                    dfp[k, :, i] = 0.0

    return dfp