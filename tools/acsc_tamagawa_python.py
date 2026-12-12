#!/usr/bin/env python3
"""Independent, standard-library implementation of Tate's local algorithm over Q.

The code is written from the mathematical Tate-algorithm specification.  It does
not import SageMath, PARI, Julia, Hecke, or any third-party package.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Sequence

ENGINE_VERSION = "0.1.0"


class TateAlgorithmError(RuntimeError):
    """Raised when a local branch cannot be certified by the implementation."""


def Q(value: object) -> Fraction:
    if isinstance(value, Fraction):
        return value
    return Fraction(str(value))


def valuation(value: Fraction | int, p: int) -> int | float:
    """Exact p-adic valuation on Q, with v_p(0)=+infinity."""
    value = Q(value)
    if value == 0:
        return math.inf
    n, d = abs(value.numerator), value.denominator
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    while d % p == 0:
        d //= p
        v -= 1
    return v


def _residue(value: Fraction | int, p: int) -> int:
    value = Q(value)
    if valuation(value, p) < 0:
        raise TateAlgorithmError(f"non-integral p-adic residue requested: {value} at p={p}")
    if value == 0:
        return 0
    n = value.numerator % p
    d = value.denominator % p
    if d == 0:
        raise TateAlgorithmError("denominator is not a p-adic unit")
    return (n * pow(d, -1, p)) % p


def _unit_inverse(value: Fraction | int, p: int) -> Fraction:
    residue = _residue(Q(value), p)
    if residue == 0:
        raise TateAlgorithmError(f"attempted to invert a non-unit modulo {p}")
    return Fraction(pow(residue, -1, p), 1)


def _lift_residue(value: Fraction | int, p: int) -> Fraction:
    return Fraction(_residue(Q(value), p), 1)


def _root_of_power(value: Fraction | int, exponent: int, p: int) -> Fraction:
    """Return the least residue root if one exists, or zero otherwise."""
    target = _residue(Q(value), p)
    for candidate in range(p):
        if pow(candidate, exponent, p) == target:
            return Fraction(candidate, 1)
    return Fraction(0, 1)


def _trim(poly: list[int]) -> list[int]:
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def _poly_rem(a: list[int], b: list[int], p: int) -> list[int]:
    a = _trim([x % p for x in a])
    b = _trim([x % p for x in b])
    if b == [0]:
        raise ZeroDivisionError("polynomial division by zero")
    inv_lc = pow(b[-1], -1, p)
    while a != [0] and len(a) >= len(b):
        shift = len(a) - len(b)
        factor = a[-1] * inv_lc % p
        for i, coefficient in enumerate(b):
            a[i + shift] = (a[i + shift] - factor * coefficient) % p
        _trim(a)
    return a


def _poly_mul_mod(a: list[int], b: list[int], modulus: list[int], p: int) -> list[int]:
    out = [0] * max(1, (len(a) + len(b) - 1))
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % p
    return _poly_rem(out, modulus, p)


def _poly_pow_mod(base: list[int], exponent: int, modulus: list[int], p: int) -> list[int]:
    result = [1]
    base = _poly_rem(base, modulus, p)
    while exponent:
        if exponent & 1:
            result = _poly_mul_mod(result, base, modulus, p)
        base = _poly_mul_mod(base, base, modulus, p)
        exponent >>= 1
    return result


def _poly_gcd(a: list[int], b: list[int], p: int) -> list[int]:
    a, b = _trim([x % p for x in a]), _trim([x % p for x in b])
    while b != [0]:
        a, b = b, _poly_rem(a, b, p)
    if a == [0]:
        return [0]
    inv = pow(a[-1], -1, p)
    return _trim([(x * inv) % p for x in a])


def finite_field_root_count(coefficients: Sequence[int], p: int) -> int:
    """Count distinct F_p roots as deg(gcd(f, X^p-X)) exactly."""
    f = _trim([int(x) % p for x in coefficients])
    if f == [0]:
        raise ValueError("zero polynomial has no finite distinct-root count")
    if len(f) == 1:
        return 0
    x_to_p = _poly_pow_mod([0, 1], p, f, p)
    # Subtract X after reducing X^p modulo f.
    degree = max(len(x_to_p), 2)
    difference = [0] * degree
    for i, coefficient in enumerate(x_to_p):
        difference[i] = coefficient % p
    difference[1] = (difference[1] - 1) % p
    gcd = _poly_gcd(f, _trim(difference), p)
    return max(0, len(gcd) - 1)


def _invariants(ainvs: Sequence[Fraction]) -> dict[str, Fraction]:
    a1, a2, a3, a4, a6 = ainvs
    b2 = a1*a1 + 4*a2
    b4 = a1*a3 + 2*a4
    b6 = a3*a3 + 4*a6
    b8 = a1*a1*a6 + 4*a2*a6 - a1*a3*a4 + a2*a3*a3 - a4*a4
    c4 = b2*b2 - 24*b4
    c6 = -b2*b2*b2 + 36*b2*b4 - 216*b6
    delta = -(b2*b2*b8 + 8*b4*b4*b4 + 27*b6*b6 - 9*b2*b4*b6)
    if delta == 0:
        raise TateAlgorithmError("singular Weierstrass equation")
    return {"b2": b2, "b4": b4, "b6": b6, "b8": b8,
            "c4": c4, "c6": c6, "delta": delta}


def _translate(ainvs: Sequence[Fraction], r: Fraction = Fraction(0),
               s: Fraction = Fraction(0), t: Fraction = Fraction(0)) -> tuple[Fraction, ...]:
    """Apply x=x'+r, y=y'+s*x'+t (u=1)."""
    a1, a2, a3, a4, a6 = ainvs
    return (
        a1 + 2*s,
        a2 - s*a1 + 3*r - s*s,
        a3 + r*a1 + 2*t,
        a4 - s*a3 + 2*r*a2 - (t + r*s)*a1 + 3*r*r - 2*s*t,
        a6 + r*a4 + r*r*a2 + r**3 - t*a3 - r*t*a1 - t*t,
    )


def _integralize_at_p(ainvs: Sequence[Fraction], p: int) -> tuple[Fraction, ...]:
    """Scale once by a p-power so each a_i is p-integral."""
    exponent = 0
    for weight, coefficient in zip((1, 2, 3, 4, 6), ainvs):
        v = valuation(coefficient, p)
        if v < 0:
            exponent = max(exponent, (-int(v) + weight - 1) // weight)
    if exponent:
        return tuple(Q(a) * (p ** (exponent * weight))
                     for a, weight in zip(ainvs, (1, 2, 3, 4, 6)))
    return tuple(map(Q, ainvs))


def _require_integral(ainvs: Sequence[Fraction], p: int, context: str) -> None:
    bad = [(i, str(a), valuation(a, p)) for i, a in zip((1, 2, 3, 4, 6), ainvs)
           if valuation(a, p) < 0]
    if bad:
        raise TateAlgorithmError(f"{context}: p-integrality lost: {bad}")


def _component_count(symbol: str) -> int:
    if symbol == "I0":
        return 1
    if symbol.startswith("I") and symbol.endswith("*"):
        n = symbol[1:-1]
        return (int(n) if n else 0) + 5
    if symbol.startswith("I"):
        return int(symbol[1:])
    return {"II": 1, "III": 2, "IV": 3, "IV*": 7,
            "III*": 8, "II*": 9}[symbol]


@dataclass(frozen=True)
class LocalReduction:
    prime: int
    kodaira_symbol: str
    reduction_class: str
    split: bool | None
    conductor_exponent: int
    minimal_discriminant_valuation: int
    tamagawa_number: int
    component_count: int
    minimal_model_ainvs: tuple[str, ...]
    minimalization_rounds: int
    ogg_identity_holds: bool
    tate_branch_conductor_exponent: int
    tame_epsilon_p: int
    wild_swan_exponent_candidate: int
    independent_tame_conductor_exponent: int | None
    conductor_derivation: str

    def invariant_payload(self) -> dict[str, object]:
        """Fields compared across implementations; model coefficients are excluded."""
        return {
            "prime": self.prime,
            "kodaira_symbol": self.kodaira_symbol,
            "reduction_class": self.reduction_class,
            "conductor_exponent": self.conductor_exponent,
            "minimal_discriminant_valuation": self.minimal_discriminant_valuation,
            "tamagawa_number": self.tamagawa_number,
            "tame_epsilon_p": self.tame_epsilon_p,
            "wild_swan_exponent_candidate": self.wild_swan_exponent_candidate,
        }


def tate_local(ainvs: Sequence[object], p: int) -> LocalReduction:
    """Compute exact local reduction data for a rational Weierstrass model at p.

    Input may have rational coefficients.  The model is first made integral at p
    by exact p-power scaling; the Tate steps then use integer/residue arithmetic.
    The implementation does not factor a global discriminant and only computes
    the requested local place.
    """
    if len(ainvs) != 5:
        raise ValueError("ainvs must contain [a1,a2,a3,a4,a6]")
    if not isinstance(p, int) or p < 2:
        raise ValueError("p must be an integer prime")
    # Trial primality test is sufficient for the small locked bad-prime support.
    if any(p % d == 0 for d in range(2, math.isqrt(p) + 1)):
        raise ValueError(f"p={p} is not prime")

    a = _integralize_at_p(tuple(map(Q, ainvs)), p)
    _require_integral(a, p, "initial scaling")

    iteration = 0
    while True:
        inv = _invariants(a)
        v_delta = int(valuation(inv["delta"], p))
        if v_delta < 0:
            raise TateAlgorithmError("integral model has negative discriminant valuation")

        if v_delta == 0:
            return _finish(p, a, "I0", "good", True, 0, 1, v_delta, 1, iteration + 1)

        a1, a2, a3, a4, a6 = a
        b2, b4, b6, b8 = (inv[k] for k in ("b2", "b4", "b6", "b8"))
        c4, c6 = inv["c4"], inv["c6"]

        # Move the singular point of the reduced cubic to (0,0).  The p=2 and
        # p=3 formulae are separate because 2 and 3 are not residue-field units.
        if p == 2:
            if valuation(b2, p) > 0:
                r = _root_of_power(a4, 2, p)
                inner = ((r + a2)*r + a4)*r + a6
                t = _root_of_power(inner, 2, p)
            else:
                r = _lift_residue(a3 * _unit_inverse(a1, p), p)
                t = _lift_residue((a4 + r*r) * _unit_inverse(a1, p), p)
        elif p == 3:
            if valuation(b2, p) > 0:
                r = _root_of_power(-b6, 3, p)
            else:
                r = _lift_residue(-b4 * _unit_inverse(b2, p), p)
            t = _lift_residue(a1*r + a3, p)
        else:
            if valuation(c4, p) > 0:
                r = _lift_residue(-b2 * Fraction(1, 12), p)
            else:
                r = _lift_residue(-(c6 + b2*c4) * Fraction(1, 12) * _unit_inverse(c4, p), p)
            t = _lift_residue(-(a1*r + a3) * Fraction(1, 2), p)

        a = _translate(a, r=r, t=t)
        _require_integral(a, p, "singular-point translation")
        if min(valuation(a[2], p), valuation(a[3], p), valuation(a[4], p)) < 1:
            raise TateAlgorithmError("singular-point translation did not place p|(a3,a4,a6)")
        inv = _invariants(a)
        b2, b4, b6, b8 = (inv[k] for k in ("b2", "b4", "b6", "b8"))
        c4 = inv["c4"]
        v_delta = int(valuation(inv["delta"], p))

        # Multiplicative reduction I_n.
        if valuation(c4, p) == 0:
            split = finite_field_root_count([-_residue(a[1], p), _residue(a[0], p), 1], p) > 0
            cp = v_delta if split else (2 if v_delta % 2 == 0 else 1)
            return _finish(p, a, f"I{v_delta}",
                           "split_multiplicative" if split else "nonsplit_multiplicative",
                           split, 1, cp, v_delta, v_delta, iteration + 1)

        # The next three additive branches are the direct low-depth termination cases.
        if valuation(a[4], p) < 2:
            return _finish(p, a, "II", "additive", None, v_delta, 1,
                           v_delta, 1, iteration + 1)
        if valuation(b8, p) < 3:
            return _finish(p, a, "III", "additive", None, v_delta - 1, 2,
                           v_delta, 2, iteration + 1)
        if valuation(b6, p) < 3:
            q = [_residue(-a[4] / (p*p), p),
                 _residue(a[2] / p, p), 1]
            cp = 3 if finite_field_root_count(q, p) > 0 else 1
            return _finish(p, a, "IV", "additive", None, v_delta - 2, cp,
                           v_delta, 3, iteration + 1)

        # Normalize the next cubic in Tate's algorithm.  Special translations
        # are needed in characteristics 2 and 3.
        if p == 2:
            s = _root_of_power(a[1], 2, p)
            t = p * _root_of_power(a[4] / (p*p), 2, p)
        elif p == 3:
            s, t = a[0], a[2]
        else:
            s = -a[0] * Fraction(1, 2)
            t = -a[2] * Fraction(1, 2)
        a = _translate(a, s=s, t=t)
        _require_integral(a, p, "additive normalization")
        if not (valuation(a[0], p) >= 1 and valuation(a[1], p) >= 1
                and valuation(a[2], p) >= 2 and valuation(a[3], p) >= 2
                and valuation(a[4], p) >= 3):
            raise TateAlgorithmError(f"additive normalization divisibility conditions failed: a={a}, vals={[valuation(x,p) for x in a]}")

        b = a[1] / p
        c = a[3] / (p*p)
        d = a[4] / (p**3)
        cubic_discriminant_opposite = (27*d*d - b*b*c*c + 4*b**3*d - 18*b*c*d + 4*c**3)
        double_root_test = 3*c - b*b

        if valuation(cubic_discriminant_opposite, p) == 0:
            roots = finite_field_root_count([_residue(d, p), _residue(c, p),
                                             _residue(b, p), 1], p)
            return _finish(p, a, "I0*", "additive", None, v_delta - 4,
                           1 + roots, v_delta, 5, iteration + 1)

        if valuation(double_root_test, p) == 0:
            # A double root: translate it to zero and determine the I_m* component group.
            if p == 2:
                r = _root_of_power(c, 2, p)
            elif p == 3:
                r = _lift_residue(c * _unit_inverse(b, p), p)
            else:
                r = _lift_residue((b*c - 9*d) * Fraction(1, 2) * _unit_inverse(double_root_test, p), p)
            a = _translate(a, r=p*r)

            m, mx, my, cp = 1, p*p, p*p, 0
            # v_p(Delta_min)=m+6 for an I_m* fibre; this valuation gives a
            # mathematical termination bound instead of an arbitrary cap.
            while m + 6 <= v_delta:
                a2t = a[1] / p
                a3t = a[2] / my
                a4t = a[3] / (p*mx)
                a6t = a[4] / (mx*my)
                _require_integral((a2t, a3t, a4t, a6t, Fraction(0)), p, "I_m* first component test")

                if valuation(a3t*a3t + 4*a6t, p) == 0:
                    q = [_residue(-a6t, p), _residue(a3t, p), 1]
                    cp = 4 if finite_field_root_count(q, p) > 0 else 2
                    break

                if p == 2:
                    t = my * _root_of_power(a6t, 2, p)
                else:
                    t = my * _lift_residue(-a3t * Fraction(1, 2), p)
                a = _translate(a, t=t)
                my *= p
                m += 1

                a2t = a[1] / p
                a3t = a[2] / my
                a4t = a[3] / (p*mx)
                a6t = a[4] / (mx*my)
                _require_integral((a2t, a3t, a4t, a6t, Fraction(0)), p, "I_m* second component test")
                if valuation(a4t*a4t - 4*a6t*a2t, p) == 0:
                    q = [_residue(a6t, p), _residue(a4t, p), _residue(a2t, p)]
                    cp = 4 if finite_field_root_count(q, p) > 0 else 2
                    break

                if p == 2:
                    a2_residue = _residue(a2t, p)
                    if a2_residue == 0:
                        raise TateAlgorithmError("I_m* quadratic test needs a unit leading coefficient")
                    r = mx * _root_of_power(a6t * _unit_inverse(a2t, p), 2, p)
                else:
                    r = mx * _lift_residue(-a4t * Fraction(1, 2) * _unit_inverse(a2t, p), p)
                a = _translate(a, r=r)
                mx *= p
                m += 1
            if cp == 0:
                raise TateAlgorithmError("I_m* component-group loop did not terminate")
            return _finish(p, a, f"I{m}*", "additive", None,
                           v_delta - m - 4, cp, v_delta, m + 5, iteration + 1)

        # Triple root: move it to zero and distinguish IV*, III*, and II*.
        if p == 2:
            r = b
        elif p == 3:
            r = _root_of_power(-d, 3, p)
        else:
            r = _lift_residue(-b * Fraction(1, 3), p)
        a = _translate(a, r=p*r)
        _require_integral(a, p, "triple-root translation")
        a3t = a[2] / (p*p)
        a6t = a[4] / (p**4)

        if valuation(a3t*a3t + 4*a6t, p) == 0:
            q = [_residue(-a6t, p), _residue(a3t, p), 1]
            cp = 3 if finite_field_root_count(q, p) > 0 else 1
            return _finish(p, a, "IV*", "additive", None, v_delta - 6,
                           cp, v_delta, 7, iteration + 1)

        if p == 2:
            t = -(p*p) * _root_of_power(a6t, 2, p)
        else:
            t = (p*p) * _lift_residue(-a3t * Fraction(1, 2), p)
        a = _translate(a, t=t)
        if valuation(a[3], p) < 4:
            return _finish(p, a, "III*", "additive", None, v_delta - 7,
                           2, v_delta, 8, iteration + 1)
        if valuation(a[4], p) < 6:
            return _finish(p, a, "II*", "additive", None, v_delta - 8,
                           1, v_delta, 9, iteration + 1)

        # Step 11: the current integral equation is non-minimal at p.
        if not (valuation(a[0], p) >= 1 and valuation(a[1], p) >= 2
                and valuation(a[2], p) >= 3 and valuation(a[3], p) >= 4
                and valuation(a[4], p) >= 6):
            raise TateAlgorithmError("Step 11 reached without the required p^i divisibility")
        previous_v_delta = v_delta
        a = tuple(coefficient / (p**weight)
                  for coefficient, weight in zip(a, (1, 2, 3, 4, 6)))
        _require_integral(a, p, "Step 11 minimal-model scaling")
        reduced_v_delta = int(valuation(_invariants(a)["delta"], p))
        if reduced_v_delta != previous_v_delta - 12:
            raise TateAlgorithmError(
                "Step 11 did not reduce the discriminant valuation by exactly 12"
            )
        iteration += 1


def _finish(p: int, ainvs: Sequence[Fraction], symbol: str, reduction: str,
            split: bool | None, conductor_exponent: int, tamagawa_number: int,
            v_delta: int, component_count: int, step: int) -> LocalReduction:
    # Ogg links outputs from this same Tate calculation. It is an internal
    # consistency check only, not an independent conductor derivation.
    ogg_f = v_delta + 1 - component_count
    ogg_ok = conductor_exponent == ogg_f
    if not ogg_ok:
        raise TateAlgorithmError(
            f"Ogg consistency failed for {symbol} at p={p}: f={conductor_exponent}, "
            f"vDelta={v_delta}, m={component_count}"
        )

    tame_epsilon = 0 if reduction == "good" else (1 if "multiplicative" in reduction else 2)
    wild_candidate = int(conductor_exponent) - tame_epsilon
    if wild_candidate < 0:
        raise TateAlgorithmError("Tate branch conductor exponent is below epsilon_p")
    independent_tame = None
    if p >= 5:
        inv = _invariants(ainvs)
        vc4 = valuation(inv["c4"], p)
        vc6 = valuation(inv["c6"], p)
        vd = valuation(inv["delta"], p)
        # For p>3, the invariant-valuation criterion independently checks
        # p-minimality; the tame conductor is then 0/1/2 by reduction type.
        is_p_minimal = not (vc4 >= 4 and vc6 >= 6 and vd >= 12)
        if not is_p_minimal:
            raise TateAlgorithmError("p>=5 invariant criterion detects a non-minimal output model")
        independent_tame = 0 if vd == 0 else (1 if vc4 == 0 else 2)
        if independent_tame != conductor_exponent:
            raise TateAlgorithmError(
                f"p>=5 independent invariant conductor check disagrees: "
                f"branch={conductor_exponent}, invariant={independent_tame}"
            )
        if wild_candidate != 0:
            raise TateAlgorithmError("wild exponent must vanish for p>=5")
        derivation = "p_gt_3_minimal_invariant_criterion"
    else:
        derivation = "tate_branch_wild_candidate_pending_independent_swan_or_functional_equation"
    return LocalReduction(
        prime=p, kodaira_symbol=symbol, reduction_class=reduction, split=split,
        conductor_exponent=int(conductor_exponent),
        minimal_discriminant_valuation=int(v_delta),
        tamagawa_number=int(tamagawa_number), component_count=int(component_count),
        minimal_model_ainvs=tuple(_fraction_text(x) for x in ainvs),
        minimalization_rounds=int(step), ogg_identity_holds=ogg_ok,
        tate_branch_conductor_exponent=int(conductor_exponent),
        tame_epsilon_p=int(tame_epsilon),
        wild_swan_exponent_candidate=int(wild_candidate),
        independent_tame_conductor_exponent=independent_tame,
        conductor_derivation=derivation,
    )


def _fraction_text(value: Fraction) -> str:
    value = Q(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
