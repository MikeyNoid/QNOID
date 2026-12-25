
def point_add(P1, P2, curve):
    if P1 is None:
        return P2
    if P2 is None:
        return P1

    p, a = curve.p, curve.a
    x1, y1 = P1
    x2, y2 = P2

    if x1 == x2 and (y1 + y2) % p == 0:
        return None

    if P1 == P2:
        if y1 == 0:
            return None
        slope = ((3*x1*x1+a)*pow(2*y1, -1, p)) % p
    else:
        slope = ((y2-y1)*pow((x2-x1) % p, -1, p)) % p

    x3 = (slope*slope-x1-x2) % p
    y3 = (slope*(x1-x3)-y1) % p
    return (x3, y3)


def point_multiply(k, point, curve):
    if k < 0:
        raise ValueError("Negative scalar unsupported.")

    result = None
    current = point

    while k:
        if k & 1:
            result = point_add(result, current, curve)
        current = point_add(current, current, curve)
        k >>= 1

    return result


def on_curve(point, curve):
    if point is None:
        return True

    x, y = point
    return (y*y-x*x*x-curve.a*x-curve.b) % curve.p == 0


def validate_curve(curve):
    if curve.p <= 3 or curve.order <= 1:
        raise ValueError("Invalid parameters.")

    if (4*curve.a**3 + 27*curve.b**2) % curve.p == 0:
        raise ValueError("Singular curve.")

    if not on_curve(curve.generator, curve):
        raise ValueError("Generator not on curve.")

    if point_multiply(curve.order, curve.generator, curve) is not None:
        raise ValueError("Configured order does not annihilate generator.")

    if not 1 <= curve.reference_private_key < curve.order:
        raise ValueError("Invalid reference scalar.")

    return True
