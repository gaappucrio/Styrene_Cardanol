# parametros.py
import numpy as np

class ParamModelo:
    # Declaração de variáveis e dimensões
    Nmom = 6                   # Número de momentos das cadeias polimericas dormentes
    Ncomp = 6                  # Número de componentes (solvente, iniciador, monomero1, monomero2, polímero)
    neq = 6 + Nmom             # Número de equacoes do sistema discretizado 
    
    # Parâmetros do integrador
    liw = neq + 20
    lrw = 40 + 9 * neq + neq**2

    # Massas molares
    Ms = 106.167               # Solvente - g/gmol
    Mm1 = 104.15               # Monomero 1 - g/gmol
    Mm2 = 300.0                # Monomero 2 - g/gmol

    # Variáveis auxiliares de estado (iniciadas em zero)
    CIin = 0.0
    Vin = 0.0
    V_t = 0.0
    
    # Volumes parciais no instante t0
    Phim1f = 0.0; Phim2f = 0.0; Phisf = 0.0; Phipf = 0.0
    
    # Volumes parciais no instante t
    Phim1_t = 0.0; Phim2_t = 0.0; Phip_t = 0.0
    
    # Momentos das cadeias polimericas vivas (Vetores)
    P = np.zeros(Nmom)
    Q = np.zeros(Nmom)
    
    # Momentos das cadeias polimericas dormentes
    mi00_t = 0.0; mi10_t = 0.0; mi01_t = 0.0; mi11_t = 0.0; mi20_t = 0.0; mi02_t = 0.0
    
    # Momentos das cadeias polimericas vivas do tipo P
    Gama00_t = 0.0; Gama10_t = 0.0; Gama01_t = 0.0; Gama11_t = 0.0; Gama20_t = 0.0; Gama02_t = 0.0
    
    # Momentos das cadeias polimericas vivas do tipo Q
    Phi00_t = 0.0; Phi10_t = 0.0; Phi01_t = 0.0; Phi11_t = 0.0; Phi20_t = 0.0; Phi02_t = 0.0