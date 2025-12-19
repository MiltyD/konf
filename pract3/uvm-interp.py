# Интерпретатор uvm-interp
# Пример использования:
# python uvm-interp.py -i uvm-output.bin -o uvm-test.json --from_addr 0 --to_addr 25

import argparse
import json

def mask(n):
    return (1 << n) - 1

MEM_SIZE = 1024
memory = [0] * MEM_SIZE
stack = []

def execute(bytecode):
    pc = 0

    while pc < len(bytecode):
        cmd_bytes = bytecode[pc:pc + 5]
        cmd = int.from_bytes(cmd_bytes, "little")

        op = cmd & mask(5)

        if op == 2:
            value = (cmd >> 5) & mask(13)
            stack.append(value)

        elif op == 5:
            addr = stack.pop()
            stack.append(memory[addr])

        elif op == 13:
            addr = (cmd >> 5) & mask(30)
            value = stack.pop()
            memory[addr] = value

        elif op == 27:
            b = stack.pop()
            a = stack.pop()
            addr = stack.pop()
            memory[addr] = a | b

        pc += 5


parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input", required=True)
parser.add_argument("-o", "--output", required=True)
parser.add_argument("--from_addr", type=int, default=0)
parser.add_argument("--to_addr", type=int, default=50)

args = parser.parse_args()

with open(args.input, "rb") as f:
    bytecode = f.read()

execute(bytecode)

dump = {
    addr: memory[addr]
    for addr in range(args.from_addr, args.to_addr)
}

with open(args.output, "w") as f:
    json.dump(dump, f, indent=2)

print("Stack:", stack)
print("Memory dump:", dump)