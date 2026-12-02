"""Ассемблер и интерпретатор учебной виртуальной машины."""

import argparse
import sys
from pathlib import Path

from assembler import integer, parse_program
from isa import encode, format_fields
from machine import checked_address, dump_memory, run


def assembler_arguments(parser):
    """Добавить параметры для запуска ассемблера."""
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")


def assemble(args):
    """Собрать программу и показать поля и байты в режиме тестирования."""
    with args.source.open(encoding="utf-8-sig", newline="") as stream:
        program = parse_program(stream)
    encoded = [encode(command) for command in program]
    args.output.write_bytes(b"".join(encoded))
    print(f"Ассемблировано команд: {len(program)}")
    if args.test:
        for command, data in zip(program, encoded):
            octets = ", ".join(f"0x{byte:02X}" for byte in data)
            print(f"{format_fields(command)} | {octets}")


def interpret(args):
    """Исполнить двоичную программу и записать дамп CSV."""
    checked_address(args.start)
    checked_address(args.end)
    if args.start > args.end:
        raise ValueError("начало диапазона больше конца")
    memory = run(args.program.read_bytes())
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        dump_memory(stream, memory, args.start, args.end)


def build_parser():
    """Настроить подкоманды ассемблера и интерпретатора."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    assembler_arguments(commands.add_parser("assemble"))
    interpreter = commands.add_parser("run")
    interpreter.add_argument("program", type=Path)
    interpreter.add_argument("output", type=Path)
    interpreter.add_argument("start", type=integer)
    interpreter.add_argument("end", type=integer)
    return parser


def main():
    """Выполнить выбранную подкоманду и обработать возможные ошибки."""
    args = build_parser().parse_args()
    try:
        if args.command == "assemble":
            assemble(args)
        else:
            interpret(args)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
