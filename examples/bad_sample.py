# examples/bad_sample.py

def very_long_function(a, b, c, d, e, f):
    result = 0
    if a > 10:
        if b > 5:
            for i in range(a):
                if i % 2 == 0:
                    result += i
                else:
                    result -= i
        else:
            while b < 5:
                b += 1
    else:
        for x in range(5):
            for y in range(3):
                if x == y:
                    result += 1

    if c > d and e < f:
        result += c * d
    else:
        result -= e * f

    result += a + b + c + d + e + f
    return result


def _process_large_a(a, b):
    result = 0
    if b > 5:
        for i in range(a):
            if i % 2 == 0:
                result += i
            else:
                result -= i
    else:
        while b < 5:
            b += 1
    return result


def _process_small_a():
    result = 0
    for x in range(5):
        for y in range(3):
            if x == y:
                result += 1
    return result


def _calculate_ce_part(c, d, e, f):
    if c > d and e < f:
        return c * d
    return -(e * f)


def very_long_function_refactored(a, b, c, d, e, f):
    # deliberately poorly refactored version for testing AI
    result = _process_large_a(a, b) if a > 10 else _process_small_a()
    result += _calculate_ce_part(c, d, e, f)
    result += a + b + c + d + e + f
    return result
