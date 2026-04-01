# modulo_var.py
# Módulo para transferência de informações entre o programa principal e as subrotinas

class VarIntegra:
    """
    flag - Define o tipo de solução dinâmica desejada
    flag = 0 (Solução Estacionária)
    flag = 1 (Solução Oscilatória periódica)
    flag = 2 (Solução Caótica)
    """
    # Declaração de variáveis do integrador dinâmico
    neq = 2                                  # Dimensão do sistema de equações diferenciais
    liw = neq + 20                           # Parâmetros do integrador DASSL
    lrw = 40 + 9 * neq + neq * neq           # Parâmetros do integrador DASSL