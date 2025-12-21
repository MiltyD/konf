#!/usr/bin/env python3
import argparse
import json
import sys
from lark import Lark, Transformer, v_args, exceptions

GRAMMAR = r"""
start: statement+

statement: const_decl
         | value

const_decl: NAME ":=" value

?value: NUMBER
      | table
      | const_ref

table: "table" "(" pair ("," pair)* ","? ")"
pair: NAME "=>" value

const_ref: "|" NAME "|"

NAME: /[A-Z]+/
NUMBER: /0[xX][0-9a-fA-F]+/

%ignore /\s+/
"""

@v_args(inline=True)
class ConfigTransformer(Transformer):
    def __init__(self):
        self.consts = {}

    def NUMBER(self, token):
        return int(token, 16)

    def NAME(self, token):
        return str(token)

    def const_decl(self, name, value):
        self.consts[name] = value
        return None

    def const_ref(self, name):
        if name not in self.consts:
            raise ValueError(f"Неизвестная константа: {name}")
        return self.consts[name]

    def pair(self, name, value):
        return name, value

    def table(self, *pairs):
        return dict(pairs)

    def value(self, v):
        return v

    def statement(self, stmt):
        return stmt

    def start(self, *items):
        for item in reversed(items):
            if item is not None:
                return item
        return {}

def main():
    parser = argparse.ArgumentParser(
        description="Учебный конфигурационный язык → JSON"
    )
    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Путь к файлу конфигурации"
    )

    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            source = f.read()

        parser = Lark(GRAMMAR, parser="lalr")
        tree = parser.parse(source)

        result = ConfigTransformer().transform(tree)

        json.dump(result, sys.stdout, indent=2, ensure_ascii=False)

    except FileNotFoundError:
        print("Ошибка: файл не найден", file=sys.stderr)
        sys.exit(1)
    except exceptions.LarkError as e:
        print("Синтаксическая ошибка:", e, file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print("Ошибка вычисления:", e, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
