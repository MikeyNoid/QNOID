"""Independent affine reference for the toy curve over F11."""

P = 11
A = 2
B = 7

GENERATOR = (6, 2)
CURVE_ORDER = 7
INFINITY = None


def is_on_curve(point):

    if point is None:
        return True

    x, y = point

    return (
        0 <= x < P
        and 0 <= y < P
        and (y*y - x*x*x - A*x - B) % P == 0
    )


def negate(point):

    if not is_on_curve(point):
        raise ValueError("Invalid point.")

    if point is None:
        return None

    x, y = point

    return (x, -y % P)


def add(first, second):

    if not is_on_curve(first):
        raise ValueError("Invalid first point.")

    if not is_on_curve(second):
        raise ValueError("Invalid second point.")

    if first is None:
        return second

    if second is None:
        return first

    x1, y1 = first
    x2, y2 = second

    if x1 == x2 and (y1 + y2) % P == 0:
        return None

    if first == second:

        numerator = (3*x1*x1 + A) % P
        denominator = (2*y1) % P

    else:

        numerator = (y2 - y1) % P
        denominator = (x2 - x1) % P

    slope = (
        numerator * pow(denominator, -1, P)
    ) % P

    x3 = (slope*slope - x1 - x2) % P
    y3 = (slope*(x1 - x3) - y1) % P

    return (x3, y3)


def double(point):

    return add(point, point)
