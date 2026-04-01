# limites.py
import sys
# from erro import erro  # Importando a função de erro que já criamos

def limites(ndim, lim, var, del_var, rpd, altol, al):
    """
    Rotina que faz teste dos limites das variáveis de entrada e dos parâmetros.
    Substitui a SUBROUTINE Limites.
    """
    i = 0
    while i < ndim:
        # Em Python lidamos com índices de 0 a ndim-1
        aux = var[i] + al * del_var[i]
        
        # lim[i, 0] é o Limite Inferior, lim[i, 1] é o Limite Superior
        if lim[i, 0] < aux < lim[i, 1]:
            i += 1
        else:
            # Reduz o tamanho do passo se bater no limite
            al = al / rpd
            if al < altol:
                print(f"AL: {al}, ALTOL: {altol}, RPD: {rpd}")
                # erro(2) # Chama a interrupção caso não consiga um passo válido
                raise ValueError('DELP muito grande: A faixa dos parametros esta sendo ultrapassada')
    
    return al # Retorna o novo passo ajustado