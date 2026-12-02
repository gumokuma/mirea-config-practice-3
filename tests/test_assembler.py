"""Проверки команд и ошибок CSV-ассемблера."""

import sys
import unittest
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from assembler import parse_program
from isa import encode, format_fields


class AssemblerTest(unittest.TestCase):
    """Сверить поля и обработку неверного ввода."""

    def test_reference_fields(self):
        """Получить поля всех четырёх команд из спецификации."""
        with (ROOT / "examples/spec.csv").open() as stream:
            program = parse_program(stream)
        self.assertEqual(program, [
            (30, 465, 877), (4, 214, 431, 525),
            (28, 626, 602, 193), (11, 164, 308),
        ])
        self.assertEqual(format_fields(program[0]), "A=30, B=465, C=877")

    def test_invalid_csv(self):
        """Сообщить номер строки при ошибке ввода."""
        for line in ("oops,1", "load,1", "load,2048,0", 'load,"12,0'):
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "строка 2"):
                    parse_program(StringIO("\n" + line))

    def test_reference_bytes(self):
        """Сравнить машинный код с байтами из методички."""
        with (ROOT / "examples/spec.csv").open() as stream:
            program = parse_program(stream)
        expected = (
            "3e 3a 6d 03 00 00",
            "c4 1a af 69 10 00",
            "5c 4e 5a 42 30 00",
            "8b 14 34 01",
        )
        self.assertEqual([encode(command) for command in program],
                         [bytes.fromhex(line) for line in expected])
