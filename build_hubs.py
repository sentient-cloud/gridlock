
from typing import Literal
import math
import subprocess
from itertools import permutations, product
from pathlib import Path

from sys import exit

print("Building model...")

command = "openscad -o out.stl --export-format binstl gridlock.scad"
print(f"> {command}")

p = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
returncode = p.wait()

if returncode != 0:
    print(f"Error generating model: exit code {returncode}")
    print("** OpenSCAD stderr **")
    print(p.stderr.read().decode())
    exit(1)

p = p.stderr.read()

print("Model done: out.stl")

print("Counting hub instances...")
instances = dict()

def eps_vec(vec: tuple[float, float, float], eps: float = 1e-6) -> tuple[float, float, float]:
    return tuple(0.0 if abs(v) < eps else v for v in vec)


def to_direction(axis: Literal["x"] | Literal["y"], angle: int, r: int = 12) -> tuple[float, float, float]:
    if axis == "x":
        return (round(math.cos(math.radians(angle)), r),
                round(math.sin(math.radians(angle)), r),
                0.0)

    elif axis == "y":
        return (0.0,
                round(-math.sin(math.radians(angle)), r),
                round(math.cos(math.radians(angle)), r))


def all_90_rotations():
    for axis in permutations([0, 1, 2]):
        for signs in product([1, -1], repeat=3):
            if signs[0] * signs[1] * signs[2] == 1:
                yield lambda p: (p[axis[0]] * signs[0], p[axis[1]] * signs[1], p[axis[2]] * signs[2])


def rotate_vectors(vectors: set[tuple[float, float, float]]) -> list[set[tuple[float, float, float]]]:
    result = []
    for rotator in all_90_rotations():
        result.append({rotator(vec) for vec in vectors})
    return result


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


def dirs_to_config_letters(dirs: set[tuple[float, float, float]]) -> list[str]:
    return sorted([vector_to_letter(v) for v in dirs], key=lambda x: (not x[0].isupper(), x))


num_connectors = 0
num_diag_connectors = 0

total_hubs = 0

for line in str(p, "utf-8").splitlines():
    line = line.strip()
    if not line.startswith("ECHO: "):
        continue
    
    total_hubs += 1
    
    x_dirs_start = line.find("[")
    x_dirs_end = line.find("]", x_dirs_start+1)
    
    y_dirs_start = line.find("[", x_dirs_end+1)
    y_dirs_end = line.find("]", y_dirs_start+1)

    if x_dirs_end - 1 == x_dirs_start:
        x_dirs = []
    else:
        x_dirs = list(map(int, map(str.strip, line[x_dirs_start+1:x_dirs_end].split(","))))

    if y_dirs_end - 1 == y_dirs_start:
        y_dirs = []
    else:
        y_dirs = list(map(int, map(str.strip, line[y_dirs_start+1:y_dirs_end].split(","))))
    
    original_dirs = dict()
    
    # convert each x_dirs and y_dirs rotation to a vector, and make a key out of them
    dirs = set()
    for angle in x_dirs:
        dirs.add(eps_vec(to_direction("x", angle, r=3)))
    for angle in y_dirs:
        dirs.add(eps_vec(to_direction("y", angle, r=3)))

    letters = None
    key = None

    for rotated in rotate_vectors(list(dirs)):
        letters = dirs_to_config_letters(rotated)
        rotated_key = tuple(letters)
        if rotated_key in instances:
            key = rotated_key
            break

    if key is None:
        letters = dirs_to_config_letters(dirs)
        key = tuple(letters)

    print(key)

    # new key, save the x_dirs and y_dirs
    if key not in instances:
        instances[key] = {
            "x_dirs": x_dirs,
            "y_dirs": y_dirs,
            "count": 1,
        }
    else:
        # key already exists, or a rotated version of it
        # since the rotation is the same, we can just increment the count
        instances[key]["count"] += 1

    for letter in letters:
        if letter[0].isupper():
            num_connectors += 1
        else:
            num_diag_connectors += 1

if num_connectors % 2 != 0:
    print("Error: odd number of connectors, should never happen")
    exit(1)

if num_diag_connectors % 2 != 0:
    print("Error: odd number of diagonal connectors, should never happen")
    exit(1)

num_connectors //= 2
num_diag_connectors //= 2

print(f"Found {len(instances)} unique hub instances (out of {total_hubs}) with {num_connectors} connectors and {num_diag_connectors} diagonal connectors.")

print("Instances found:")
for key, value in instances.items():
    print(f"dirs: {key}")
    print(f"    x_dirs: {value['x_dirs']}")
    print(f"    y_dirs: {value['y_dirs']}")
    print(f"    count: {value['count']}")

print("Generating hubs...")


hubs_dir = Path("hubs")

if hubs_dir.exists() and not hubs_dir.is_dir():
    print(f"Error: {hubs_dir} exists and is not a directory")
    exit(1)

hubs_dir.mkdir(exist_ok=True)

files = list(hubs_dir.glob("hub_*.stl"))

if len(files) > 0:
    print(f"Warning: {hubs_dir} already contains files, which may be overwritten.")
    print("Delete all files matching hub_*.stl in hubs_dir? (Y/n)", end=" ")

    while True:
        answer = input().strip().lower()
        if answer in ("y", "yes", ""):
            for file in files:
                print(f"Deleting {file}")
                file.unlink()
            break
        elif answer in ("n", "no"):
            print("Keeping existing files.")
            break
        else:
            print("Please answer with 'Y' or 'N'.")

for i, (key, value) in enumerate(instances.items()):
    hub_path = hubs_dir / f"hub_{i:02}_c{value['count']}_{"".join(key)}.stl"
    
    print(f"Generating hub {key}...")
    
    x_dirs = str(value["x_dirs"]).replace(" ", "")
    y_dirs = str(value["y_dirs"]).replace(" ", "")
    
    command = f"openscad -o {str(hub_path.absolute())} --export-format binstl -D \"\\$fn=64\" -D \"x_dirs={x_dirs}\" -D \"y_dirs={y_dirs}\" make_hub.scad"
    print(f"> {command}")
    
    p = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    returncode = p.wait()

    if returncode != 0:
        print(f"Error generating hub {key}: exit code {returncode}")
        print("** OpenSCAD stderr **")
        print(p.stderr.read().decode())

print(f"Hubs done. Generated {len(instances)} hubs in {hubs_dir}, in the format hub_XX_cYY_ZZ.stl")
print("XX = hub index, YY = count needed, ZZ = configuration word")

print("Generating connectors...")

connector_length = 0
diag_connector_length = 0
connector_diameter = 0
pin_diameter = 0
pin_length = 0
pin_tolerance = 0.15

# parse the config.scad file for unknown values
with open("config.scad", "r") as f:
    lines = f.readlines()
    
    spacing = 0
    vert_len = 0
    
    for line in lines:
        if line.startswith("$vert_len"):
            vert_len = float(line.split("=")[1].strip().rstrip(";"))
        elif line.startswith("$hole_depth"):
            pin_length = float(line.split("=")[1].strip().rstrip(";"))
        elif line.startswith("$pipe_od"):
            connector_diameter = float(line.split("=")[1].strip().rstrip(";"))
        elif line.startswith("$pipe_id"):
            pin_diameter = float(line.split("=")[1].strip().rstrip(";"))
        elif line.startswith("$spacing"):
            spacing = float(line.split("=")[1].strip().rstrip(";"))

if vert_len == 0 or pin_length == 0 or connector_diameter == 0 or pin_diameter == 0 or spacing == 0:
    print("Error: Could not parse required connector values from config.scad")
    exit(1)

connector_length = spacing - vert_len * 2 - pin_tolerance
diag_connector_length = spacing * math.sqrt(2) - 2 * (vert_len + math.sqrt(2) * vert_len - vert_len - connector_diameter / 2) - pin_tolerance
pin_length = pin_length - pin_tolerance * 4
pin_diameter = pin_diameter - pin_tolerance

print(f"connector_length = {connector_length}")
print(f"diag_connector_length = {diag_connector_length}")
print(f"connector_diameter = {connector_diameter}")
print(f"pin_length = {pin_length}")
print(f"pin_diameter = {pin_diameter}")

connector_name = f"connector_00_c{num_connectors}.stl"
connector_path = hubs_dir / connector_name

diag_connector_name = f"connector_01_c{num_diag_connectors}.stl"
diag_connector_path = hubs_dir / diag_connector_name

connector_command = f"openscad -o {str(connector_path.absolute())} --export-format binstl -D \"\\$fn=64\" -D \"length={connector_length}\" -D \"outer_d={connector_diameter}\" -D \"pin_d={pin_diameter}\" -D \"pin_len={pin_length}\" make_connector.scad"
diag_connector_command = f"openscad -o {str(diag_connector_path.absolute())} --export-format binstl -D \"\\$fn=64\" -D \"length={diag_connector_length}\" -D \"outer_d={connector_diameter}\" -D \"pin_d={pin_diameter}\" -D \"pin_len={pin_length}\" make_connector.scad"

files = list(hubs_dir.glob("connector_*.stl"))

if len(files) > 0:
    print(f"Warning: {hubs_dir} already contains files, which may be overwritten.")
    print("Delete all files matching connector_*.stl in hubs_dir? (Y/n)", end=" ")

    while True:
        answer = input().strip().lower()
        if answer in ("y", "yes", ""):
            for file in files:
                print(f"Deleting {file}")
                file.unlink()
            break
        elif answer in ("n", "no"):
            print("Keeping existing files.")
            break
        else:
            print("Please answer with 'Y' or 'N'.")

print(f"Generating connector: {connector_name}...")
print(f"> {connector_command}")
connector_p = subprocess.Popen(connector_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
connector_returncode = p.wait()

if connector_returncode != 0:
    print(f"Error generating connector {connector_name}: exit code {connector_returncode}")
    print("** OpenSCAD stderr **")
    print(connector_p.stderr.read().decode())

print(f"Generating diagonal connector: {diag_connector_name}...")
print(f"> {diag_connector_command}")
diag_connector_p = subprocess.Popen(diag_connector_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
diag_connector_returncode = diag_connector_p.wait()

if diag_connector_returncode != 0:
    print(f"Error generating diagonal connector {diag_connector_name}: exit code {diag_connector_returncode}")
    print("** OpenSCAD stderr **")
    print(diag_connector_p.stderr.read().decode())

print(f"Connectors done. Generated {connector_name} and {diag_connector_name} in {hubs_dir}")