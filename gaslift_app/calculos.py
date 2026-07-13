"""
Módulo de cálculos de ingeniería de Gas Lift (Levantamiento Artificial por Gas).

Todas las funciones son una traducción directa de las macros VBA originales
del archivo INTER_1_1_def.xls (UserForms y Módulos), conservando las mismas
fórmulas, constantes y unidades.

Unidades típicas usadas en el libro original:
- Presiones: LPC (lb/pulg2, psi)
- Profundidades: MPIE (miles de pies)
- Producción: BFD / MBFD (barriles fluido por día / miles de bbl por día)
- Diámetros: pulgadas
"""

import math


# ---------------------------------------------------------------------------
# Utilidades comunes
# ---------------------------------------------------------------------------

def factor_correccion_gas(gg: float, p_lpc: float, dn: float) -> float:
    """
    Calcula el factor de corrección de columna de gas (FG) usado para
    trasladar una presión de superficie a la profundidad de la válvula
    (o viceversa), en función de la gravedad específica del gas (gg),
    la presión absoluta (p_lpc, ya en LPC manométrica, se le suma 14.7
    internamente) y la profundidad en miles de pies (dn).

    Esta rutina se repite idéntica en Hoja4, Módulo1, Módulo2, UserForm6,
    UserForm7, UserForm8, UserForm11, UserForm13, UserForm15, Módulo8/9.
    """
    p = p_lpc + 14.7
    azb = (3.6059 - 8.3492 * gg) * 0.0001
    azc = (2.0677 - 6.5555 * gg + 6.0806 * gg ** 2) * 0.0000001
    bzb = (3.4157 * gg - 1.3882) * 0.00001
    bzc = (2.5713 * gg - 2.3486 * gg ** 2 - 0.79398) * 0.00000001
    az = 1.0009 + azb * p + azc * p ** 2
    bz = bzb * p + bzc * p ** 2
    a = 548.8 * az
    b = 548.8 * bz + 15.6 * az
    c = 15.6 * bz
    sr = math.sqrt(b ** 2 - 4 * a * c)
    rg = 0.14926 - 0.10341 * gg
    k5 = 2 * c * (b + sr)
    k6 = 2 * c * (b - sr)
    k7 = 4 * a * c
    mg = 1 / (rg * sr)
    fg = ((k5 * dn + k7) / (k6 * dn + k7)) ** mg
    return fg


# ---------------------------------------------------------------------------
# 1. Tiempo de ciclo óptimo (TC) - Hoja2 / UserForm4 / Módulo3 / Módulo4
# ---------------------------------------------------------------------------

def calcular_tc_optimo(factor: float, ff: float, dt: float, w: float,
                        api: float, ip: float, dov: float,
                        max_iter: int = 200, tol: float = 0.05) -> dict:
    """
    Calcula el tiempo de ciclo óptimo (TC) de un pozo de gas lift intermitente
    mediante iteración (Newton-Raphson simplificado), igual que el botón
    "CALCULO DEL TC ÓPTIMO" del libro original.

    factor : tiempo de desahogo
    ff     : factor de resbalamiento (0.05 es común)
    dt     : diámetro interno de la tubería (pulg)
    w      : corte de agua (fracción, 0-1)
    api    : grados API del crudo
    ip     : índice de productividad
    dov    : profundidad de la válvula (MPIE)
    """
    bt = 0.97143 * dt ** 2
    sgo = 141.5 / (131.5 + api)
    densf = 0.433 * (w + (1 - w) * sgo)
    alfa = (densf * ip) / (1.44 * bt)
    cm = ff * dov
    c4 = math.exp(alfa * factor)
    ka = cm * c4 ** 2
    kb = alfa * c4 * (1 - cm)
    kc = c4 * (1 + cm)

    t = 3 * factor
    for _ in range(max_iter):
        eat = math.exp(alfa * t)
        tc = (eat + ka * (1 / eat) - kc) / kb
        if abs(tc - t) < tol:
            break
        t = (t - tc) / ((alfa * (eat - ka * (1 / eat)) / kb) - 1) + t

    return {
        "BT": bt, "SGO": sgo, "DENSF": densf, "ALFA": alfa,
        "CM": cm, "C4": c4, "KA": ka, "KB": kb, "KC": kc,
        "TC_OPTIMO": t,
    }


# ---------------------------------------------------------------------------
# 2. Índice de productividad (IP) por ciclo - Hoja3 / UserForm3
# ---------------------------------------------------------------------------

def calcular_ip_ciclo(qf: float, w: float, api: float, pwh: float, ff: float,
                       dn: float, dt: float, psbh: float, dpt: float,
                       t: float) -> dict:
    """
    Calcula el Índice de Productividad (IP) y el tamaño de la columna de
    líquido en el fondo (Q), a partir de datos de producción y presiones,
    igual que Hoja3 / UserForm3.

    qf   : producción (MBFD)
    w    : % AyS (fracción)
    api  : grados API
    pwh  : presión de cabezal (LPC)
    ff   : factor de resbalamiento
    dn   : profundidad de la válvula (MPIE)
    dt   : diámetro interno de la tubería (pulg)
    psbh : presión de yacimiento (LPC)
    dpt  : profundidad del tope de las perforaciones (MPIE)
    t    : tiempo de ciclo (min)
    """
    ba = 1.399 * dt * dt
    pwhfg = pwh * math.exp(1.524 * math.log(1 + dn / 54))
    cm = ff * dn
    densf = ((1 - w) * 61270.0) / (131.5 + api) + 433 * w
    denst = 167 - 1.43 * api
    ass = -pwhfg + psbh + (dn - dpt) * denst
    q = (t * qf) / (1.399 * (dt * dt) * (1 - cm))
    alff = math.log((ass - cm * q * densf) / (ass - q * densf))
    ip = ba * 1000 * alff / ((t - dn) * densf)

    return {
        "BA": ba, "PWHFG": pwhfg, "CM": cm, "DENSF": densf, "DENST": denst,
        "ASS": ass, "Q": q, "ALFF": alff, "IP": ip,
    }


# ---------------------------------------------------------------------------
# 3. Presiones de válvula PCVC / PCVO - Hoja4 / Módulo1 / Módulo2 / UserForm6
# ---------------------------------------------------------------------------

def calcular_pcvc_pcvo(pcsoc: float, pcscc: float, dn: float, gg: float) -> dict:
    """
    Calcula la presión de cierre (PCVC) y apertura (PCVO) de la válvula
    de gas lift a nivel de la misma, a partir de las presiones de
    apertura/cierre en superficie.

    pcsoc : presión de apertura de superficie (LPC)
    pcscc : presión de cierre de superficie (LPC)
    dn    : profundidad de la columna de gas (MPIE)
    gg    : gravedad específica del gas
    """
    fgc = factor_correccion_gas(gg, pcscc, dn)
    pcvc = fgc * pcscc

    fgo = factor_correccion_gas(gg, pcsoc, dn)
    pcvo = fgo * pcsoc

    return {"FGC": fgc, "PCVC": pcvc, "FGO": fgo, "PCVO": pcvo}


# ---------------------------------------------------------------------------
# 4. Volumen de gas de compresión requerido (VGC) - Módulo5 / Módulo6 / UserForm5
# ---------------------------------------------------------------------------

def calcular_vgc_requerido(dt: float, dn: float, api: float, ays: float,
                            en_miles: bool = True) -> dict:
    """
    Calcula el volumen de gas de compresión requerido (VGC) para una
    válvula de gas lift, según el diámetro nominal de tubería.

    dt   : diámetro EXTERNO de la tubería (pulg) — valores válidos típicos:
           2.375, 2.876, 3.5 (cualquier otro valor se trata como 4.5")
    dn   : profundidad de la válvula (MPIE)
    api  : grados API
    ays  : % AyS (0-100)
    en_miles : si True divide entre 1000 (como Módulo6/UserForm5);
               si False, no divide (como Módulo5).
    """
    apic = api * (1 - ays / 100) + (10 * ays / 100)

    if dt == 2.375:
        factor = 19
    elif dt == 2.876:
        factor = 28
    elif dt == 3.5:
        factor = 42
    else:
        factor = 73  # se asume 4.5"

    vgc = (0.000054 * dn ** 2 + dn) * (factor / (apic + 5))
    if en_miles:
        vgc = vgc / 1000

    return {"APIC": apic, "FACTOR_DT": factor, "VGC": vgc}


# ---------------------------------------------------------------------------
# 5. Volumen de gas total (VGS) - Hoja5 / UserForm7
# ---------------------------------------------------------------------------

def calcular_vgs(pcsoc: float, pcscc: float, qgi: float, toc: float,
                  pcvo: float, pcvc: float, dn: float, l: float,
                  dc: float, dt: float, dl: float, gg: float) -> dict:
    """
    Calcula el volumen total de gas que entra a la tubería (VGS),
    desglosado en aporte del anular (VGA), del múltiple (VGE) y de la
    línea de gas (VGL).

    pcsoc : presión de apertura de superficie (LPC)
    pcscc : presión de cierre de superficie (LPC)
    qgi   : caudal de gas actual (MPCD)
    toc   : tiempo en que la válvula permanece abierta (min)
    pcvo  : presión de apertura de la válvula a nivel de la misma (LPC)
    pcvc  : presión de cierre de la válvula a nivel de la misma (LPC)
    dn    : profundidad de la válvula (MPIE)
    l     : longitud de la línea de gas (MPIE)
    dc    : diámetro interno del csg (pulg)
    dt    : diámetro externo de la tubería (pulg)
    dl    : diámetro interno de la línea de gas (pulg)
    gg    : gravedad del gas
    """
    ba = 5.45415 * (dc * dc - dt * dt)
    bl = 5.454 * dl * dl
    zgl = 1 - 0.00019385 * (pcsoc + 14.7)
    thov = 15.6 * dn + 88.8
    vgl = 35.374 * bl * l * (pcsoc - pcscc) / 545 / zgl

    po = pcsoc + 14.7
    azb = (3.6059 - 8.3492 * gg) * 0.0001
    azc = (2.0677 - 6.5555 * gg + 6.0806 * gg ** 2) * 0.0000001
    bzb = (3.4157 * gg - 1.3882) * 0.00001
    bzc = (2.5713 * gg - 2.3486 * gg ** 2 - 0.79398) * 0.00000001
    az = 1.0009 + azb * po + azc * po ** 2
    bz = bzb * po + bzc * po ** 2
    zga = az + bz * dn / 2

    po = pcscc + 14.7
    az = 1.0009 + azb * po + azc * po ** 2
    bz = bzb * po + bzc * po ** 2
    zgc = az + bz * dn / 2

    vga = 35.374 * ba * dn * (pcsoc + pcvo) / ((1005 + thov) * zga)
    vga = vga - 35.374 * ba * dn * (pcscc + pcvc) / ((1005 + thov) * zgc)
    vge = qgi * toc / 1.44

    vga1 = round(vga, 2)
    vge1 = round(vge, 2)
    vgl1 = round(vgl, 2)
    vgs1 = round(vga1 + vge1 + vgl1, 2)

    return {"VGA": vga1, "VGE": vge1, "VGL": vgl1, "VGS": vgs1}


# ---------------------------------------------------------------------------
# 6. Presión de prueba (PT) y diagnóstico rápido de válvula - Hoja8/UserForm8
# ---------------------------------------------------------------------------

def calcular_pt(qf: float, w: float, api: float, pwh: float, ff: float,
                 dn: float, dt: float, t: float, gg: float) -> dict:
    """
    Calcula la presión de prueba (PT) de la válvula de gas lift.

    qf  : producción (MBFD)
    w   : corte de agua (fracción)
    api : grados API
    pwh : presión de cabezal (LPC)
    ff  : factor de resbalamiento
    dn  : profundidad de la válvula (MPIE)
    dt  : diámetro interno de la tubería (pulg)
    t   : tiempo de ciclo (min)
    gg  : gravedad del gas
    """
    bt = 0.9714 * dt ** 2
    sgo = 141.5 / (131.5 + api)
    densf = ((1 - w) * 433 * 141.5 / (131.5 + api)) + 433 * w
    qc = qf * t / 1440  # bbl/ciclo
    qi = (qc / bt) / (1 - (ff * dn))

    fg = factor_correccion_gas(gg, pwh, dn)
    pt = pwh * fg + qi * densf

    return {"BT": bt, "SGO": sgo, "DENSF": densf, "QC": qc, "QI": qi,
            "FG": fg, "PT": pt}


def diagnostico_valvula_simple(pt: float, gg: float, pwh: float, dn: float,
                                pcso_observada: float) -> dict:
    """
    Diagnóstico rápido: compara la PCSO calculada a partir de PT con la
    observada en el disco de presión, para determinar si la válvula está
    dañada (UserForm8, CommandButton5).
    """
    fg = factor_correccion_gas(gg, pwh, dn)
    pcso1 = pt / fg
    pcso2 = round(pcso1, 0)
    pcso3 = round(pcso_observada, 0)
    if pcso3 == pcso2:
        diagnostico = "VÁLVULA DAÑADA"
    else:
        diagnostico = "VÁLVULA OPERA — VERIFIQUE LA CALIBRACIÓN"

    return {"FG": fg, "PCSO_calculada": pcso1, "PCSO_redondeada": pcso2,
            "diagnostico": diagnostico}


# ---------------------------------------------------------------------------
# 7. Calibración de válvula: resorte y fuelle - UserForm11 / UserForm15
# ---------------------------------------------------------------------------

def calibracion_valvula_resorte(ptr: float, r: float, pcso_observada: float,
                                 pt: float, gg: float, dn: float,
                                 tolerancia: float = 30) -> dict:
    """
    Verifica la calibración de una válvula tipo RESORTE, comparando la
    PCSO calculada teóricamente contra la observada en el disco
    (UserForm11, rama VAL_RES).

    ptr : presión de calibración por cierre de la VLG (LPC)
    r   : relación Af/Ap
    pcso_observada : PCSO observada en el disco (LPC)
    pt  : presión de prueba (obtenida de calcular_pt)
    gg  : gravedad del gas
    dn  : profundidad de la válvula (MPIE)
    """
    fg = factor_correccion_gas(gg, pcso_observada, dn)
    pcso_cal = (ptr - pt * r) / ((1 - r) * fg)
    pcso2 = round(pcso_cal, 0)
    pcso3 = round(pcso_observada, 0)

    if abs(pcso3 - pcso2) <= tolerancia:
        diagnostico = "VÁLVULA OK"
    else:
        diagnostico = "VÁLVULA POSIBLEMENTE DESCALIBRADA"

    return {"FG": fg, "PCSO_calculada": pcso_cal, "PCSO_redondeada": pcso2,
            "diagnostico": diagnostico}


def calibracion_valvula_fuelle(ptr: float, r: float, temp: float,
                                pcso_observada: float, pt: float, gg: float,
                                dn: float, tolerancia: float = 30) -> dict:
    """
    Verifica la calibración de una válvula tipo FUELLE, que incluye
    corrección por temperatura (UserForm11, rama VAL_FUELLE).

    temp : temperatura a nivel de la VLG
    (resto de parámetros como en calibracion_valvula_resorte)
    """
    fg = factor_correccion_gas(gg, pcso_observada, dn)
    a2 = 0.083 * (temp - 60)
    b2 = 1 + 0.002283 * (temp - 60)
    pcvc = (1 - r) * ptr * b2 - a2
    pcso_cal = (pcvc - pt * r) / ((1 - r) * fg)
    pcso2 = round(pcso_cal, 0)
    pcso3 = round(pcso_observada, 0)

    if abs(pcso3 - pcso2) <= tolerancia:
        diagnostico = "VÁLVULA OK"
    else:
        diagnostico = "VÁLVULA POSIBLEMENTE DESCALIBRADA"

    return {"FG": fg, "A2": a2, "B2": b2, "PCVC": pcvc,
            "PCSO_calculada": pcso_cal, "PCSO_redondeada": pcso2,
            "diagnostico": diagnostico}


def verificar_r_disenio_resorte(ptr: float, pcso: float, pt: float, gg: float,
                                 dn: float, rd: float) -> dict:
    """
    Calcula la relación R (Af/Ap) real de una válvula tipo resorte a
    partir de la PCVO y la compara contra el R de diseño (UserForm15,
    rama VAL_RES).
    """
    fg = factor_correccion_gas(gg, pcso, dn)
    pcvo = pcso * fg
    pcvo1 = round(pcvo, 2)
    r = round((pcvo1 - ptr) / (pcvo1 - pt), 3)
    rd_r = round(rd, 3)
    diagnostico = "VÁLVULA OK" if r == rd_r else \
        "VERIFIQUE EL R MÁS CERCANO Y COMPARE CON EL R DE DISEÑO"

    return {"FG": fg, "PCVO": pcvo1, "R_calculado": r, "R_diseno": rd_r,
            "diagnostico": diagnostico}
