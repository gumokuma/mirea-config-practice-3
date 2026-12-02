"""Проверки интерпретатора и единого адресного пространства."""

import sys
import unittest
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from assembler import parse_program
from isa import encode
from machine import dump_memory, run


def assemble_example(name):
    """Собрать один из примеров в машинные байты."""
    with (ROOT / "examples" / name).open() as stream:
        return b"".join(map(encode, parse_program(stream)))


class MachineTest(unittest.TestCase):
    """Проверить исполнение и формат дампа."""

    def test_copy(self):
        """Скопировать исходный массив и сохранить дамп CSV."""
        memory = run(assemble_example("copy.csv"))
        self.assertEqual(memory[600:603], [12, 34, 56])
        self.assertEqual(memory[610:613], [12, 34, 56])
        dump = StringIO()
        dump_memory(dump, memory, 610, 612)
        self.assertEqual(dump.getvalue(), "address,value\n610,12\n611,34\n612,56\n")

    def test_unified_memory(self):
        """Прочитать первый байт программы командой чтения данных."""
        source = "load,500,0\nread,500,600,0\n"
        program = b"".join(map(encode, parse_program(StringIO(source))))
        self.assertEqual(run(program)[600], program[0])

    def test_popcnt(self):
        """Проверить ноль, смешанные биты и все 30 установленных битов."""
        memory = run(assemble_example("popcnt.csv"))
        self.assertEqual(memory[620:623], [4, 0, 30])

    def test_invalid_binary(self):
        """Отклонить неизвестную и оборванную команды."""
        for data in (b"\x00", b"\x1e\x00"):
            with self.subTest(data=data):
                with self.assertRaisesRegex(ValueError, "адрес команды 0"):
                    run(data)

    def test_indirect_out_of_bounds(self):
        """Сообщить о выходе косвенного адреса за пределы памяти."""
        source = "load,500,2047\nread,500,600,1\n"
        program = b"".join(map(encode, parse_program(StringIO(source))))
        with self.assertRaisesRegex(ValueError, "адрес 2048 вне памяти"):
            run(program)
