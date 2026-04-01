# principal.py
import numpy as np
import scipy.stats as stats
import sys
import os

from variaveis import var
from leitura import leitura, FortranReader
from inversa import inversa
from enxame0 import enxame0
from regres0 import regres0

def main():
    print("Iniciando a Estimação de Parâmetros...")
    
    leitura()
    Pred = np.zeros((var.Nexp, var.NVsai, var.NVsai))

    reader = FortranReader('dadosbusca.dat')
    
    IST = int(reader.read(1))
    RegConf = int(reader.read(1))
    Niter = int(reader.read(1))
    Npt = int(reader.read(1))
    
    if Npt == 0: RegConf = 0
    if IST != 0: RegConf = 0
    
    C1, C2 = reader.read(2)
    Wo, Wf = reader.read(2)
    Rpd = reader.read(1)
    LB = reader.read(1)
    Ftol = reader.read(1)
    ALtol = reader.read(1)
    alfa = reader.read(1)

    print(f"[CONFIG] IST={IST}, RegConf={RegConf}, Niter={Niter}, Npt={Npt}")
    print(f"[CONFIG] C1={C1}, C2={C2}, Wo={Wo}, Wf={Wf}")
    print(f"[CONFIG] alfa={alfa}, Ftol={Ftol}, ALtol={ALtol}, Rpd={Rpd}")

    relatorio = open('relatorio.dat', 'w')
    reg_conf_file = None
    if RegConf == 1 and IST == 0:
        reg_conf_file = open('RegConf.dat', 'w')
    grafico = open('grafico.dat', 'w')

    relatorio.write("\n     RESULTADOS DA ESTIMACAO\n\n")
    relatorio.write(f"   Numero de Experimentos = {var.Nexp}\n")
    relatorio.write(f"   Numero de Variáveis de Entrada = {var.NVent}\n")
    relatorio.write(f"   Numero de Variáveis de Saida = {var.NVsai}\n")

    if IST == 0 or IST == 1:
        var.Npar = int(reader.read(1))
        
        var.Param = np.zeros(var.Npar)
        Sigma = np.zeros(var.Npar)
        Cov = np.zeros((var.Npar, var.Npar))
        Cor = np.zeros((var.Npar, var.Npar))
        Plim = np.zeros((var.Npar, 2))
        DP = np.zeros(var.Npar)
        
        for i in range(var.Npar):
            var.Param[i] = reader.read(1)
            
        for i in range(var.Npar):
            plim_vals = reader.read(2)
            Plim[i, 0] = plim_vals[0]
            Plim[i, 1] = plim_vals[1]
            
        for i in range(var.Npar):
            DP[i] = reader.read(1)

        print(f"[CONFIG] Npar={var.Npar}, Params iniciais={var.Param}")
        print(f"[CONFIG] NVsai={var.NVsai}, Nexp={var.Nexp}, NData={var.NData}")
        print(f"[CONFIG] GL esperado = {var.Nexp * var.NVsai} - {var.Npar} = {var.Nexp * var.NVsai - var.Npar}")

    var.X = np.copy(var.XM)
    
    for k in range(var.Nexp):
        for j in range(var.NVsai):
            if var.EVY[k, j, j] != 0:
                var.EVYinv[k, j, j] = 1.0 / var.EVY[k, j, j]
            else:
                var.EVYinv[k, j, j] = 1.0

    Fobj = 0.0
    if Npt != 0:
        Fobj, var.Param = enxame0(IST, RegConf, Niter, Npt, C1, C2, Wo, Wf, Plim)

    IT, Fobj, Cov, Pred = regres0(IST, Niter, Rpd, LB, Ftol, ALtol, Plim, DP)

    if IST == 0 or IST == 1:
        diag_cov = np.clip(np.diag(Cov), 0.0, None)
        Sigma = np.sqrt(diag_cov)
        
        for i in range(var.Npar):
            for j in range(var.Npar):
                if Cov[i, i] > 0 and Cov[j, j] > 0:
                    Cor[i, j] = Cov[i, j] / np.sqrt(Cov[i, i] * Cov[j, j])
                else:
                    Cor[i, j] = 0.0

    if IST == 2: var.Npar = 0
    GL = float(var.Nexp * var.NVsai - var.Npar)
    
    if GL <= 0:
        print(f"AVISO: Graus de liberdade = {GL:.0f} (não positivo).")
        TS = 0.0; Chi2 = 0.0; Chi2_inf = 0.0
    else:
        alfa_valido = np.clip(alfa, 0.001, 0.999)
        TS = stats.t.ppf((1.0 + alfa_valido) / 2.0, df=GL)
        Chi2 = stats.chi2.ppf((1.0 + alfa_valido) / 2.0, df=GL)
        Chi2_inf = stats.chi2.ppf((1.0 - alfa_valido) / 2.0, df=GL)

    if RegConf == 1 and IST == 0 and GL > 0:
        print('Imprimindo a Regiao de Confianca')
        if var.Npar > 0:
            F_stat = stats.f.ppf(alfa_valido, dfn=var.Npar, dfd=GL)
            Freg = Fobj * (1.0 + (float(var.Npar) / GL) * F_stat)
        else:
            F_stat = 0.0
            Freg = Fobj
            
        print(f"Freg calculado = {Freg:.6e}")
        
        if os.path.exists('Saida_tudo.dat') and reg_conf_file and not np.isnan(Freg):
            Pmax = np.copy(var.Param)
            Pmin = np.copy(var.Param)
            NPreg = 0
            
            reader_saida = FortranReader('Saida_tudo.dat')
            elementos_por_linha = 2 + var.Npar + 1
            
            while True:
                linha_dados = reader_saida.read(elementos_por_linha)
                if not linha_dados or (isinstance(linha_dados, list) and len(linha_dados) < elementos_por_linha):
                    break
                
                F_val = linha_dados[-1]
                PP = np.array(linha_dados[2:2+var.Npar])
                
                if F_val < Freg:
                    reg_conf_file.write(f"{','.join(map(str, PP))},{F_val}\n")
                    Pmax = np.maximum(Pmax, PP)
                    Pmin = np.minimum(Pmin, PP)
                    NPreg += 1
                        
            print(f'Numero de pontos na RC {NPreg}, Freg: {Freg:.6e}')
            reg_conf_file.close()

    relatorio.write(f"\n Numero de Iteracoes = {IT}\n")
    relatorio.write(f" Funcao Objetivo = {Fobj:.6e}\n")
    relatorio.write(f" Graus de Liberdade = {GL:.6e}\n")
    relatorio.write(f" Chi2 superior = {Chi2:.6e}\n")
    relatorio.write(f" Chi2 inferior = {Chi2_inf:.6e}\n")

    if IST == 0 or IST == 1:
        relatorio.write("\n   Parâmetros Estimados, Limites de Confiança e Desvio Padrão\n")
        relatorio.write(f"{'Param':>15} {'LimInf':>15} {'LimSup':>15} {'DesvPad':>15}\n")
        
        for i in range(var.Npar):
            lim_inf = var.Param[i] - var.Param[i] * TS * Sigma[i]
            lim_sup = var.Param[i] + var.Param[i] * TS * Sigma[i]
            relatorio.write(f"   Param({i+1:02d}) = {var.Param[i]:.6e}  {lim_inf:.6e}  {lim_sup:.6e}  {Sigma[i]:.6e}\n")
            
    relatorio.close()
    grafico.close()
    print("Execução finalizada com sucesso.")

if __name__ == '__main__':
    main()