"""Calculador determinístico de tamaño de muestra según Fidias G. Arias (Cap. 7.3, pp. 88–90)."""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Literal

Z_TEXTBOOK = {95: 2.0, 99: 3.0}
Z_EXACT = {90: 1.645, 95: 1.96, 99: 2.576}

# Tabla de Harvard (Ramírez 2010, citada en Arias p. 90) para 95% de confianza y p=50%
HARVARD_TABLE: dict[int | str, dict[int, int]] = {
    500: {5: 222, 6: 83},
    1000: {4: 385, 5: 286, 6: 91},
    1500: {3: 638, 4: 441, 5: 316, 6: 94},
    2000: {3: 714, 4: 476, 5: 333, 6: 95},
    2500: {2: 1250, 3: 760, 4: 500, 5: 345, 6: 97},
    3000: {2: 1364, 3: 811, 4: 517, 5: 353, 6: 98},
    3500: {2: 1458, 3: 843, 4: 530, 5: 359, 6: 98},
    4000: {2: 1538, 3: 870, 4: 541, 5: 364, 6: 98},
    4500: {2: 1607, 3: 891, 4: 519, 5: 36, 6: 98},
    5000: {2: 1667, 3: 909, 4: 556, 5: 370, 6: 98},
    6000: {2: 1765, 3: 938, 4: 568, 5: 375, 6: 98},
    7000: {2: 1842, 3: 949, 4: 574, 5: 378, 6: 98},
    8000: {2: 1905, 3: 976, 4: 580, 5: 381, 6: 99},
    9000: {2: 1957, 3: 989, 4: 584, 5: 383, 6: 99},
    10000: {1: 5000, 2: 2000, 3: 1000, 4: 588, 5: 385, 6: 99},
    15000: {1: 6000, 2: 2143, 3: 1034, 4: 600, 5: 390, 6: 99},
    20000: {1: 6667, 2: 2222, 3: 1053, 4: 606, 5: 392, 6: 100},
    25000: {1: 7143, 2: 2273, 3: 1064, 4: 610, 5: 394, 6: 100},
    50000: {1: 8333, 2: 2381, 3: 1087, 4: 617, 5: 397, 6: 100},
    100000: {1: 9091, 2: 2439, 3: 1099, 4: 621, 5: 398, 6: 100},
    "infinita": {1: 10000, 2: 2500, 3: 1111, 4: 625, 5: 400, 6: 100},
}


def calcular_tamano_muestra(
    tipo: Literal["proporcion", "media"],
    *,
    N: int | None = None,
    confianza: int = 95,
    error_pct: float = 5.0,
    p: float = 0.5,
    desviacion_s: float | None = None,
    usar_z_exacto: bool = False,
) -> dict[str, float | int | str | None]:
    """Calcula el tamaño de muestra según las fórmulas de Arias (pp. 88–90)."""
    if not (0 < error_pct <= 20):
        raise ValueError("El error muestral debe estar entre 0 y 20% (típicamente 1% a 5%).")

    if usar_z_exacto:
        if confianza not in Z_EXACT:
            raise ValueError(f"Confianza exacta soportada: {list(Z_EXACT)}")
        zc = Z_EXACT[confianza]
    else:
        if confianza not in Z_TEXTBOOK:
            raise ValueError(f"Confianza según Arias (p. 89) soportada: {list(Z_TEXTBOOK)}")
        zc = Z_TEXTBOOK[confianza]

    e = error_pct / 100.0
    zc2 = zc * zc
    poblacion_tipo = "finita" if N is not None else "infinita"

    if tipo == "proporcion":
        if not (0.0 < p < 1.0):
            raise ValueError("La proporción p debe expresarse entre 0 y 1 (ej. 0.40 o 0.50).")
        q = 1.0 - p
        if N is not None:
            if N <= 1:
                raise ValueError("N debe ser mayor que 1 para población finita.")
            n_exact = (N * zc2 * p * q) / (((N - 1) * (e**2)) + (zc2 * p * q))
            formula = "n = (N · Zc² · p · q) / ((N - 1) · e² + Zc² · p · q)"
        else:
            n_exact = (zc2 * p * q) / (e**2)
            formula = "n = (Zc² · p · q) / e²"
    else:
        if desviacion_s is None or desviacion_s <= 0:
            raise ValueError("Para estimar la media poblacional debes indicar desviacion_s > 0.")
        s2 = desviacion_s**2
        if N is not None:
            if N <= 0:
                raise ValueError("N debe ser positivo.")
            n_exact = (N * zc2 * s2) / ((N * (e**2)) + (zc2 * s2))
            formula = "n = (N · Zc² · S²) / (N · e² + Zc² · S²)"
        else:
            n_exact = (zc2 * s2) / (e**2)
            formula = "n = (Zc² · S²) / e²"

    n_redondeado = math.ceil(n_exact)
    k_sistematico = round(N / n_redondeado, 2) if N is not None and n_redondeado > 0 else None

    return {
        "tipo": tipo,
        "poblacion": poblacion_tipo,
        "N": N,
        "confianza_pct": confianza,
        "zc": zc,
        "zc2": round(zc2, 4),
        "error_pct": error_pct,
        "p": p if tipo == "proporcion" else None,
        "q": round(1.0 - p, 4) if tipo == "proporcion" else None,
        "desviacion_s": desviacion_s if tipo == "media" else None,
        "formula": formula,
        "n_exacto": round(n_exact, 4),
        "n_redondeado": n_redondeado,
        "constante_k_sistematico": k_sistematico,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calculador muestral Fidias G. Arias (Cap. 7.3).")
    parser.add_argument("--tipo", choices=["proporcion", "media"], default="proporcion")
    parser.add_argument("--N", type=int, default=None, help="Tamaño de la población (omitir si es infinita).")
    parser.add_argument("--confianza", type=int, default=95, help="Nivel de confianza (95 o 99).")
    parser.add_argument("--error", type=float, default=5.0, help="Margen de error porcentual (ej. 5).")
    parser.add_argument("--p", type=float, default=0.5, help="Proporción esperada (0-1).")
    parser.add_argument("--s", type=float, default=None, help="Desviación típica S (para media).")
    parser.add_argument("--zc-exacto", action="store_true", help="Usar Z=1.96/2.576 en lugar de Z=2/3 del texto.")
    args = parser.parse_args(argv)

    res = calcular_tamano_muestra(
        args.tipo,
        N=args.N,
        confianza=args.confianza,
        error_pct=args.error,
        p=args.p,
        desviacion_s=args.s,
        usar_z_exacto=args.zc_exacto,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
