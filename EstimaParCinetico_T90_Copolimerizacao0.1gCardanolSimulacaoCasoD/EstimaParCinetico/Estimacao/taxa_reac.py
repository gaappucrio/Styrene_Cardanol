import numpy as np
from prop_fisicas import massa_especifica
from gel import efgel

def taxa_reac(t, vol, D, cin, phis, phi_m1, phi_m2, temp, x_imp, cinh, rpar):
    """
    Cálculo da Taxa de Reação completo com matrizes de momentos.
    Substitui a SUBROUTINE Taxa_Reac.
    """
    p_safe = np.zeros(10)
    if rpar is not None and len(rpar) > 0:
        tam = min(len(rpar), 10)
        p_safe[:tam] = rpar[:tam]

    rg = 1.987
    gp, gt, f0 = efgel(temp, phis/vol, phi_m1/vol, phi_m2/vol, p_safe)
    
    f1 = 0.7
    f2 = 0.6
    kd = 1.7e14 * np.exp(-30000.0 / (rg * temp)) * 3600.0 
    kdm = 2.190e5 * np.exp(-27440.0 / (rg * temp)) * 3600.0

    kp11 = 3.816e10 * np.exp(-7.067e3 / (rg * temp)) * gp[0]
    ktc11 = 1.26e9 * np.exp(-1680.0 / (rg * temp)) * 3600.0 * gt[0]
    ktd11 = 2.052e8 * np.exp(-153.0e3 / (rg * temp)) * gt[0]
    ktr11 = 2.463e5 * np.exp(-10280.0 / (rg * temp)) * 3600.0 * 1.20038
    
    kp22 = 0.0
    ktc22 = ktc11
    ktd22 = ktd11
    ktr22 = 0.0

    r12 = 0.0
    r21 = 0.0
    kp12 = kp11 * (10.0**(p_safe[0])) 
    kp21 = kp11 * (10.0**(p_safe[1]))
    psi = 0.0
    ktc12 = psi * (ktc11 * ktc22)**0.5
    ktd12 = psi * (ktd11 * ktd22)**0.5
    
    ktr12 = 0.0; ktr21 = 0.0; ktrx1 = 0.0; ktrx2 = 0.0
    ktri1 = 0.0; ktri2 = 0.0
    kh = 0.0; kdp11 = 0.0; kdp12 = 0.0; kdp21 = 0.0; kdp22 = 0.0

    mi00, mi10, mi01, mi11, mi20, mi02 = D[0:6]

    taxa_r = kd * cin if cin > 0 else 0.0
    
    rho = massa_especifica(temp)
    mm1, mm2 = 104.15, 300.0
    
    cm1 = (rho[2] * phi_m1) / (mm1 * vol) if (vol > 0 and phi_m1 > 0) else 0.0
    cm2 = (rho[3] * phi_m2) / (mm2 * vol) if (vol > 0 and phi_m2 > 0) else 0.0
    cinib = cinh if cinh > 0 else 0.0

    rckr = 2.0 * f1 * taxa_r / (cm1 + cm2) if (cm1+cm2) > 0 else 0.0

    kt11 = ktc11 + ktd11
    kt12 = ktc12 + ktd12
    kt22 = ktc22 + ktd22
    
    denom_ks = (kp21 + ktr21)*cm1 + kh*cinib
    ks = ((kp12 + ktr12)*cm2) / denom_ks if denom_ks != 0 else 0.0

    gama00 = 0.0
    if cinib == 0.0:
        num = rckr*(cm1 + cm2) + 2.0 * kdm * (cm1**3.0)
        den = kt11 + 2.0*kt12*ks + kt22*(ks**2.0)
        if den > 0 and num > 0:
            gama00 = np.sqrt(num / den)
    else:
        par_a = -(kt11 + 2.0*kt12*ks + kt22*(ks**2.0))
        par_b = -kh * cinib * (1.0 + ks)
        par_c = rckr*(cm1 + cm2) + 2.0*kdm*(cm1**3.0)
        delta = par_b**2.0 - 4.0*par_a*par_c
        if delta >= 0 and par_a != 0:
            par_d = np.sqrt(delta) / (2.0*par_a)
            par_e = -par_b / (2.0*par_a)
            gama00 = (par_e - par_d) if abs(par_e) < abs(par_d) else 0.0

    phi00 = ks * gama00

    taxa_x = (ktrx1*gama00 + ktrx2*phi00)*x_imp
    taxa_in = (kd*cin + ktri1*cin*gama00 + ktri2*cin*phi00) if cin > 0 else 0.0
    taxa_inib = kh * cinib * (gama00 + phi00)

    taxa_mon1 = (rckr + (kp11+ktr11)*gama00 + (kp21+ktr21)*phi00)*cm1 + 2.0*kdm*(cm1**3.0)
    taxa_mon2 = (rckr + (kp12+ktr12)*gama00 + (kp22+ktr22)*phi00)*cm2

    # =========================================================================
    # A MÁGICA DE VOLTA: Equações completas da matriz de momentos (Gama e Phi)
    # =========================================================================
    a11 = kp12*cm2 + kt11*gama00 + kt12*phi00 + ktr11*cm1 + ktr12*cm2 + ktrx1*x_imp + ktri1*cin + kdp12*mi00 + kh*cinib 
    a12 = -(kp21*cm1 + kdp21*mi00)
    a21 = kp12*cm2 + kdp12*mi00
    a22 = -(kp21*cm1 + kt12*gama00 + kt22*phi00 + ktr21*cm1 + ktr22*cm2 + ktrx2*x_imp + ktri2*cin + kdp21*mi00 + kh*cinib) 
    
    detA = a11*a22 - a12*a21
    gama10, phi10, gama01, phi01, gama20, phi20, gama02, phi02, gama11, phi11 = [0.0]*10
    
    if detA != 0:
        # Gama10 e Phi10
        b1 = rckr*cm1 + 2.0*kdm*(cm1**3.0) + kp21*phi00*cm1 + kp11*gama00*cm1 + ktr11*cm1*gama00 + ktr21*cm1*phi00 + ktrx1*x_imp*gama00 + ktri1*cin*gama00 + kdp11*gama00*mi10 + kdp21*phi00*mi10    
        b2 = - (kdp12*mi10*gama00 + kdp22*mi10*phi00)
        gama10 = (a22*b1 - a12*b2)/detA
        phi10  = (-a21*b1 + a11*b2)/detA

        # Gama01 e Phi01
        b1 = kdp11*gama00*mi01 + kdp21*phi00*mi01
        b2 = - rckr*cm2 - kp12*cm2*gama00 - kp22*cm2*phi00 - ktr12*cm2*gama00 - ktr22*cm2*phi00 - ktrx2*x_imp*phi00 - ktri2*cin*phi00 - kdp12*mi01*gama00 - kdp22*mi01*phi00
        gama01 = (a22*b1 - a12*b2)/detA
        phi01  = (-a21*b1 + a11*b2)/detA

        # Gama20 e Phi20
        b1 = rckr*cm1 + 2.0*kdm*(cm1**3.0) + kp11*cm1*(gama00 + 2.0*gama10) + kp21*cm1*(phi00 + 2.0*phi10) + ktr11*cm1*gama00 + ktr21*cm1*phi00 + ktrx1*x_imp*gama00 + ktri1*cin*gama00 + kdp11*(2.0*gama10*mi10 + gama00*mi20) + kdp21*(2.0*phi10*mi10 + phi00*mi20)
        b2 = - kdp12*(2.0*gama10*mi10 + gama00*mi20) - kdp22*(2.0*phi10*mi10 + phi00*mi20)
        gama20 = (a22*b1 - a12*b2)/detA
        phi20  = (-a21*b1 + a11*b2)/detA

        # Gama02 e Phi02
        b1 = kdp11*(2.0*gama01*mi01 + gama00*mi02) + kdp21*(2.0*phi01*mi01 + phi00*mi02)
        b2 = - rckr*cm2 - kp12*cm2*(gama00 + 2.0*gama01) - kp22*cm2*(phi00 + 2.0*phi01) - ktr12*cm2*gama00 - ktr22*cm2*phi00 - ktrx2*x_imp*phi00 - ktri2*cin*phi00 - kdp12*(2.0*gama01*mi01 + gama00*mi02) - kdp22*(2.0*phi01*mi01 + phi00*mi02)
        gama02 = (a22*b1 - a12*b2)/detA
        phi02  = (-a21*b1 + a11*b2)/detA

        # Gama11 e Phi11
        b1 = kp11*cm1*gama01 + kp21*cm1*phi01 + kdp11*(gama01*mi10 + gama10*mi01 + gama00*mi11) + kdp21*(phi01*mi10 + phi10*mi01 + phi00*mi11) 
        b2 = - kp12*cm2*gama10 - kp22*cm2*phi10 - kdp12*(gama10*mi01 + gama01*mi10 + gama00*mi11) - kdp22*(phi10*mi01 + phi01*mi10 + phi00*mi11) 
        gama11 = (a22*b1 - a12*b2)/detA
        phi11  = (-a21*b1 + a11*b2)/detA

    # Taxas das cadeias polimericas dormentes
    s1 = (ktc11/2.0)*gama00**2.0 + ktc12*gama00*phi00 + (ktc22/2.0)*phi00**2.0
    s2 = ktd11*gama00**2.0 + 2.0*ktd12*gama00*phi00 + ktd22*phi00**2.0
    s3 = (ktr11*cm1 + ktr12*cm2)*gama00 + (ktr21*cm1 + ktr22*cm2)*phi00
    s6 = (kdp11 + kdp12)*gama00*mi00 + (kdp21 + kdp22)*phi00*mi00 + kh*cinib*(gama00 + phi00) 
    rmi_00 = s1 + s2 + s3 + x_imp*(ktrx1*gama00 + ktrx2*phi00) + cin*(ktri1*gama00 + ktri2*phi00) - s6  
    
    s1 = ktc11*gama00*gama10 + ktc12*(gama00*phi10 + gama10*phi00) + ktc22*phi00*phi10
    s2 = ktd11*gama00*gama10 + ktd12*(gama00*phi10 + gama10*phi00) + ktd22*phi00*phi10
    s3 = (ktr11*cm1 + ktr12*cm2)*gama10 + (ktr21*cm1 + ktr22*cm2)*phi10
    s6 = (kdp11 + kdp12)*gama00*mi10 + (kdp21 + kdp22)*phi00*mi10 + kh*cinib*(gama10 + phi10)
    rmi_10 = s1 + s2 + s3 + x_imp*(ktrx1*gama10 + ktrx2*phi10) + cin*(ktri1*gama10 + ktri2*phi10) - s6
    
    s1 = ktc11*gama00*gama01 + ktc12*(gama00*phi01 + gama01*phi00) + ktc22*phi00*phi01
    s2 = ktd11*gama00*gama01 + ktd12*(gama00*phi01 + gama01*phi00) + ktd22*phi00*phi01
    s3 = (ktr11*cm1 + ktr12*cm2)*gama01 + (ktr21*cm1 + ktr22*cm2)*phi01
    s6 = (kdp11 + kdp12)*gama00*mi01 + (kdp21 + kdp22)*phi00*mi01 + kh*cinib*(gama01 + phi01)
    rmi_01 = s1 + s2 + s3 + x_imp*(ktrx1*gama01 + ktrx2*phi01) + cin*(ktri1*gama01 + ktri2*phi01) - s6
    
    s1 = ktc11*(gama00*gama11 + gama01*gama10)
    s2 = ktc12*(gama00*phi11 + gama01*phi10 + gama10*phi01 + gama11*phi00)
    s3 = ktc22*(phi00*phi11 + phi01*phi10)
    s4 = (ktr11*cm1 + ktr12*cm2)*gama11 + (ktr21*cm1 + ktr22*cm2)*phi11
    s5 = (ktd11*gama11 + ktd12*phi11)*gama00 + (ktd12*gama11 + ktd22*phi11)*phi00
    s6 = (kdp11 + kdp12)*gama00*mi11 + (kdp21 + kdp22)*phi00*mi11 + kh*cinib*(gama11 + phi11)
    rmi_11 = s1 + s2 + s3 + s4 + s5 + x_imp*(ktrx1*gama11 + ktrx2*phi11) + cin*(ktri1*gama11 + ktri2*phi11) - s6
    
    s1 = ktc11*(gama00*gama20 + gama10**2.0)
    s2 = ktc12*(gama00*phi20 + 2.0*gama10*phi10 + gama20*phi00)
    s3 = ktc22*(phi00*phi20 + phi10**2.0)
    s4 = (ktr11*cm1 + ktr12*cm2)*gama20 + (ktr21*cm1 + ktr22*cm2)*phi20
    s5 = (ktd11*gama20 + ktd12*phi20)*gama00 + (ktd12*gama20 + ktd22*phi20)*phi00
    s6 = (kdp11 + kdp12)*gama00*mi20 + (kdp21 + kdp22)*phi00*mi20 + kh*cinib*(gama20 + phi20)
    rmi_20 = s1 + s2 + s3 + s4 + s5 + x_imp*(ktrx1*gama20 + ktrx2*phi20) + cin*(ktri1*gama20 + ktri2*phi20) - s6  
    
    s1 = ktc11*(gama00*gama02 + gama01**2.0)
    s2 = ktc12*(gama00*phi02 + 2.0*gama01*phi01 + gama02*phi00)
    s3 = ktc22*(phi00*phi02 + phi01**2.0)
    s4 = (ktr11*cm1 + ktr12*cm2)*gama02 + (ktr21*cm1 + ktr22*cm2)*phi02
    s5 = (ktd11*gama02 + ktd12*phi02)*gama00 + (ktd12*gama02 + ktd22*phi02)*phi00
    s6 = (kdp11 + kdp12)*gama00*mi02 + (kdp21 + kdp22)*phi00*mi02 + kh*cinib*(gama02 + phi02)
    rmi_02 = s1 + s2 + s3 + s4 + s5 + x_imp*(ktrx1*gama02 + ktrx2*phi02) + cin*(ktri1*gama02 + ktri2*phi02) - s6

    taxa = np.array([
        0.0, 
        -taxa_in, 
        -taxa_mon1, 
        -taxa_mon2, 
        -taxa_x, 
        -taxa_inib, 
        rmi_00, rmi_10, rmi_01, rmi_11, rmi_20, rmi_02
    ], dtype=np.float64)

    return taxa