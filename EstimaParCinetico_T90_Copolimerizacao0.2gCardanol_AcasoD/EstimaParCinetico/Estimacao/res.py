import numpy as np
from prop_fisicas import massa_especifica
from taxa_reac import taxa_reac

def res(t, y, param):
    # Equivalente ao info(10)=3 do DASSL: garante que as variáveis sejam sempre positivas!
    y_safe = np.maximum(y, 0.0)
    
    # Proteção extra para o volume não ser zero e causar divisão por zero
    vol = max(y_safe[0], 1e-12)      
    cin = y_safe[1]       
    phi_m1 = y_safe[2]    
    phi_m2 = y_safe[3]    
    cx = y_safe[4]        
    cinh = y_safe[5]      
    D = y_safe[6:12]      

    phis = 0.0       
    temp = 90.0 + 273.15  
    mm1 = 104.15     
    mm2 = 300.0      

    rho = massa_especifica(temp)
    taxa = taxa_reac(t, vol, D, cin, phis, phi_m1, phi_m2, temp, cx, cinh, param)

    fator1 = (1.0 / rho[2]) - (1.0 / rho[4])
    fator2 = (1.0 / rho[3]) - (1.0 / rho[4])
    ld1 = (taxa[2] * fator1 + taxa[3] * fator2) * vol

    dydt = np.zeros(12)

    dydt[0] = ld1                                            
    dydt[1] = taxa[1] - (cin / vol) * ld1                    
    dydt[2] = taxa[2] * vol * mm1 / rho[2]                   
    dydt[3] = taxa[3] * vol * mm2 / rho[3]                   
    dydt[4] = taxa[4] - (cx / vol) * ld1                     
    dydt[5] = taxa[5] - (cinh / vol) * ld1                   

    for i in range(6):
        dydt[6 + i] = taxa[6 + i] - (D[i] / vol) * ld1

    return dydt