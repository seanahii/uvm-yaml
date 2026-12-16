"""Тесты тестовой задачи: поэлементный bswap() над вектором длины 7."""

import unittest

from uvm.encoder import encode_program
from uvm.machine import bswap, run_program
from uvm.parser import parse_file

VECTOR_LENGTH = 7

TASK_CASES = [
    (
        "examples/task/vector_1.yaml", 0, 8,
        [0x010203, 0x0A0B0C, 0x123456, 0x7FFFFF, 0x000001, 0x00FF00,
         0x654321],
    ),
    (
        "examples/task/vector_2.yaml", 100, 107,
        [1, 2, 3, 4, 5, 6, 7],
    ),
    (
        "examples/task/vector_3.yaml", 500, 520,
        [0, 0x400000, 0x112233, 0x00ABCD, 0x7A7A7A, 0x000100, 0x5F0E1D],
    ),
]

VECTOR_1_RESULT = [
    0x03020100, 0x0C0B0A00, 0x56341200, 0xFFFF7F00, 0x01000000,
    0x00FF0000, 0x21436500,
]


def run_example(path):
    """Ассемблирует и выполняет пример, возвращает память данных."""
    return run_program(encode_program(parse_file(path))).data


class TaskTest(unittest.TestCase):
    """Проверки трёх программ тестовой задачи."""

    def test_vectors(self):
        """Новый вектор равен поэлементному bswap исходного."""
        for path, source, target, values in TASK_CASES:
            with self.subTest(path=path):
                self.assertEqual(len(values), VECTOR_LENGTH)
                data = run_example(path)
                src = data[source:source + VECTOR_LENGTH]
                dst = data[target:target + VECTOR_LENGTH]
                self.assertEqual(src, values)
                self.assertEqual(dst, [bswap(value) for value in values])

    def test_vector_1_explicit(self):
        """Результат первого примера совпадает с расчётом вручную."""
        path, _, target, _ = TASK_CASES[0]
        data = run_example(path)
        self.assertEqual(
            data[target:target + VECTOR_LENGTH], VECTOR_1_RESULT,
        )

    def test_only_vectors_changed(self):
        """Вне двух векторов память данных остаётся нулевой."""
        for path, source, target, _ in TASK_CASES:
            with self.subTest(path=path):
                data = list(run_example(path))
                for start in (source, target):
                    data[start:start + VECTOR_LENGTH] = [0] * VECTOR_LENGTH
                self.assertFalse(any(data))


if __name__ == "__main__":
    unittest.main()
