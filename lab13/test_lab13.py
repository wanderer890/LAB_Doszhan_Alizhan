"""Проверка программы из лабораторной работы 13."""
import unittest
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from random import Random

from lab13 import combine, run, summarize
from seats13 import register_students


class StatsTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(run([], summarize), (0, 0, 0, 0.0))

    def test_single_60(self):
        self.assertEqual(run([[60]], summarize), (1, 60, 1, 60.0))

    def test_boundaries(self):
        self.assertEqual(run([[0, 59, 60, 100]], summarize),
                         (4, 219, 2, 54.75))

    def test_unequal_blocks(self):
        data = [10, 20, 30, 90, 100, 70, 60]
        blocks = [data[:1], data[1:6], data[6:]]
        self.assertEqual(run(blocks, summarize), run([data], summarize))

    def test_empty_block_among_others(self):
        self.assertEqual(run([[50], [], [70]], summarize),
                         (2, 120, 1, 60.0))

    def test_average_of_averages_is_wrong(self):
        parts = [summarize([100]), summarize([0, 0, 0])]
        self.assertEqual(combine(parts)[3], 25.0)  # а не (100 + 0) / 2

    def test_one_and_many_workers_same(self):
        random = Random(13)
        grades = [random.randrange(101) for _ in range(2000)]
        blocks = [grades[i:i + 250] for i in range(0, 2000, 250)]
        base = run(blocks, summarize)
        for pool in (ThreadPoolExecutor, ProcessPoolExecutor):
            for workers in (1, 2, 4):
                self.assertEqual(run(blocks, summarize, pool, workers), base)

    def test_seats(self):
        self.assertEqual(register_students(20, 5, 4), (5, 0))


if __name__ == '__main__':
    unittest.main()
