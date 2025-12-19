# Ассемблер uvm-asm:
# Пример использования:
# python uvm-asm.py -i uvm-input.yaml -o uvm-output.bin

import argparse
import yaml


def mask(n):
    return (1 << n) - 1

def asm_load(B: int):
    cmd = 2
    cmd |= (B & mask(13)) << 5
    return cmd.to_bytes(5, "little")

def asm_read():
    cmd = 5
    return cmd.to_bytes(5, "little")

def asm_write(B: int):
    cmd = 13
    cmd |= (B & mask(30)) << 5
    return cmd.to_bytes(5, "little")


def asm_or():
    cmd = 27
    return cmd.to_bytes(5, "little")

def asm(program):
    binary = b""

    for cmd in program:
        if cmd["op"] == "load":
            binary += asm_load(cmd["arg"])

        elif cmd["op"] == "read":
            binary += asm_read()

        elif cmd["op"] == "write":
            binary += asm_write(cmd["arg"])

        elif cmd["op"] == "or":
            binary += asm_or()

    return binary


def test():
    assert list(asm_load(328)) == [
        0x02, 0x29, 0x00, 0x00, 0x00
    ]

    assert list(asm_read()) == [
        0x05, 0x00, 0x00, 0x00, 0x00
    ]

    assert list(asm_write(493)) == [
        0xAD, 0x3D, 0x00, 0x00, 0x00
    ]

    assert list(asm_or()) == [
        0x1B, 0x00, 0x00, 0x00, 0x00
    ]


test()


parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input", required=True)
parser.add_argument("-o", "--output", required=True)
parser.add_argument("-t", "--test", default="0")

args = parser.parse_args()

with open(args.input, "r") as f:
    data = yaml.load(f, Loader=yaml.FullLoader)

program = data["program"]
test_mode = int(args.test) != 0

if test_mode:
    print("Intermediate representation:")
    for cmd in program:
        print(cmd)

binary = asm(program)

with open(args.output, "wb") as f:
    f.write(binary)

print("Commands:", len(program))
print("Bytes:", len(binary))

if test_mode:
    for b in binary:
        print(hex(b), end=" ")
    print()