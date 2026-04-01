# leitura.py
import numpy as np
import os
import sys
from variaveis import var

class FortranReader:
    """
    Simula perfeitamente o comportamento do comando READ(*,*) do Fortran.
    Lê a quantidade solicitada de dados e DESCARTA o resto da linha,
    avançando o cursor sempre para a próxima linha.
    """
    def __init__(self, filepath):
        self.linhas = []
        if not os.path.exists(filepath):
            print(f"ERRO: Arquivo {filepath} não encontrado na pasta!")
            sys.exit(1)
        with open(filepath, 'r', encoding='latin-1') as f:
            for line in f:
                linha_limpa = line.split('!')[0].replace(',', ' ')
                nums = []
                for token in linha_limpa.split():
                    token_ajustado = token.replace('d', 'e').replace('D', 'e')
                    try:
                        nums.append(float(token_ajustado))
                    except ValueError:
                        pass
                if nums:
                    self.linhas.append(nums)
        self.linha_idx = 0
        self.col_idx = 0

    def read(self, count):
        vals = []
        while len(vals) < count and self.linha_idx < len(self.linhas):
            linha_atual = self.linhas[self.linha_idx]
            disponiveis = len(linha_atual) - self.col_idx
            faltam = count - len(vals)
            
            if disponiveis >= faltam:
                vals.extend(linha_atual[self.col_idx : self.col_idx + faltam])
                self.col_idx += faltam
            else:
                vals.extend(linha_atual[self.col_idx:])
                self.linha_idx += 1
                self.col_idx = 0
        
        # O SEGREDO DO FORTRAN: Ao final do READ, descarta o resto da linha atual!
        if self.col_idx > 0:
            self.linha_idx += 1
            self.col_idx = 0
            
        if count == 1:
            return vals[0] if vals else 0.0
        return vals

def leitura():
    """Equivalente à SUBROUTINE Leitura."""
    reader = FortranReader('dadosexp.dat')
    
    dims = reader.read(4)
    var.Nexp = int(dims[0])
    var.NVent = int(dims[1])
    var.NVsai = int(dims[2])
    var.NData = int(dims[3])

    var.XM = np.zeros((var.Nexp, var.NVent))
    var.X = np.zeros((var.Nexp, var.NVent))
    var.YM = np.zeros((var.Nexp, var.NVsai))
    var.Y = np.zeros((var.Nexp, var.NVsai))
    var.EVY = np.zeros((var.Nexp, var.NVsai, var.NVsai))
    var.EVYinv = np.zeros((var.Nexp, var.NVsai, var.NVsai))
    var.Tempo = np.zeros(var.NData)

    for k in range(var.Nexp):
        row = reader.read(var.NVent)
        if var.NVent == 1:
            var.XM[k, 0] = row
        else:
            var.XM[k, :] = row

    tempo = reader.read(var.NData)
    if var.NData == 1:
        var.Tempo[0] = tempo
    else:
        var.Tempo[:] = tempo

    for k in range(var.Nexp):
        for j in range(var.NVsai - 1):
            val = reader.read(1)
            var.YM[k, j] = val
            var.EVY[k, j, j] = (val * 0.12)**2.0
            
        val_ult = reader.read(1)
        var.YM[k, -1] = val_ult
        var.EVY[k, -1, -1] = (val_ult * 0.10)**2.0

    print("Leitura do arquivo de dados concluída com sucesso.")