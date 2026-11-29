"""Тестовые сценарии 1-7 из плана тестирования лабораторной работы 12."""
import asyncio
import unittest

from lab12 import run_pipeline


def run(coro):
    return asyncio.run(coro)


def good(n):
    return [{'student': f'S{i}', 'grade': 60 + i} for i in range(n)]


class PipelineTests(unittest.TestCase):
    def test_1_all_valid(self):
        s = run(run_pipeline(good(4), verbose=False))
        self.assertEqual(s['processed'], 4)
        self.assertEqual(s['errors'], [])

    def test_2_empty_name(self):
        data = [{'student': '', 'grade': 90}] + good(3)
        s = run(run_pipeline(data, verbose=False))
        self.assertEqual(len(s['errors']), 1)
        self.assertEqual(s['processed'], 3)

    def test_3_grade_out_of_range(self):
        data = [{'student': 'A', 'grade': -1}, {'student': 'B', 'grade': 101}]
        s = run(run_pipeline(data, verbose=False))
        self.assertEqual(len(s['errors']), 2)
        self.assertEqual(s['processed'], 0)

    def test_4_maxsize_1_no_loss(self):
        s = run(run_pipeline(good(6), maxsize=1, verbose=False))
        self.assertEqual(s['processed'], 6)

    def test_5_two_consumers_faster(self):
        one = run(run_pipeline(good(6), consumers=1, verbose=False))
        two = run(run_pipeline(good(6), consumers=2, verbose=False))
        self.assertLess(two['elapsed'], one['elapsed'])

    def test_6_exception_in_process(self):
        async def broken(record):
            raise ValueError('сбой')
        s = run(asyncio.wait_for(
            run_pipeline(good(3), processor=broken, verbose=False), 5))
        self.assertEqual(len(s['errors']), 3)  # join завершился

    def test_7_empty_input(self):
        s = run(run_pipeline([], verbose=False))
        self.assertEqual(s['processed'], 0)
        self.assertEqual(s['average'], 0.0)

    def test_timeout(self):
        s = run(run_pipeline(good(2), timeout=0.01, verbose=False))
        self.assertEqual(len(s['errors']), 2)


if __name__ == '__main__':
    unittest.main()
