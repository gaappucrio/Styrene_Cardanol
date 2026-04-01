import sys

def erro(n):
    """
    Rotina que retorna mensagens de erro e interrompe a estimação.
    Substitui a SUBROUTINE Erro(N).
    """
    mensagens_erro = {
        1: 'DELX muito grande: A faixa das variaveis independentes esta sendo ultrapassada',
        2: 'DELP muito grande: A faixa dos parametros esta sendo ultrapassada',
        3: 'Nao eh caracterizada a convergencia para um minimo: Aproximacao linear eh ruim',
        4: 'O numero maximo de iteracoes foi excedido'
    }

    # Busca a mensagem no dicionário, se não achar retorna 'ERRO' genérico
    mensagem = mensagens_erro.get(n, 'ERRO')
    
    print(mensagem)
    
    # Interrompe a execução do script (equivalente ao STOP)
    sys.exit(1)