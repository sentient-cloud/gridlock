import math

from typing import Literal

def to_direction(axis: Literal["x"] | Literal["y"], angle: int, r: int = 12) -> tuple[float, float, float]:
    if axis == "x":
        return (round(math.cos(math.radians(angle)), r),
                round(math.sin(math.radians(angle)), r),
                0.0)

    elif axis == "y":
        return (0.0,
                round(-math.sin(math.radians(angle)), r),
                round(math.cos(math.radians(angle)), r))


# print(to_direction("x", -90))
# print(to_direction("y", 90))


from itertools import product, permutations

def all_90_rotations():
    for axis in permutations([0, 1, 2]):
        for signs in product([1, -1], repeat=3):
            if signs[0] * signs[1] * signs[2] == 1:
                yield lambda p: (p[axis[0]] * signs[0], p[axis[1]] * signs[1], p[axis[2]] * signs[2])

def rotate_vectors(vectors: list[tuple[float, float, float]]):
    result = []
    for rotator in all_90_rotations():
        result.append([rotator(vec) for vec in vectors])
    return result

from pprint import pprint

# vecs = [(1, 0, 0), (1, 1, 0)]

# pprint(rotate_vectors(vecs))


def vector_to_letter(v: tuple[float, float, float]) -> str:
    x, y, z = v
    
    len = math.sqrt(x**2 + y**2 + z**2)

    if len < 0.01:
        return "O" # origin, idk

    x, y, z = x / len, y / len, z / len
    
    ax, ay, az = abs(x), abs(y), abs(z)

    if ax > 0.99 and ax > ay and ax > az:
        return "F" if x > 0 else "B"

    if ay > 0.99 and ay > ax and ay > az:
        return "R" if y > 0 else "L"
    
    if az > 0.99 and az > ax and az > ay:
        return "U" if z > 0 else "D"

    axes = sorted([(x, 0), (y, 1), (z, 2)], key=lambda x: abs(x[0]), reverse=True)[:2]
    
    letters = ["f", "r", "u", "b", "l", "d"]
    return "".join([letters[x[1] + 3] if x[0] < 0 else letters[x[1]] for x in axes])
