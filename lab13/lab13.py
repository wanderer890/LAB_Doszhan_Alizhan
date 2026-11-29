"""Лабораторная работа 13. Последовательно, потоки и процессы."""
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from random import Random
from statistics import median
from time import perf_counter, sleep


def summarize(block):
    """Возвращает (количество, сумма, число оценок >= 60) для блока."""
    count = total = passed = 0
    for grade in block:
        count += 1
        total += grade
        passed += grade >= 60
    return count, total, passed


def load_and_summarize(block):
    sleep(0.1)  # Только имитация ожидания ввода-вывода.
    return summarize(block)


def combine(parts):
    """Объединяет частичную статистику (не среднее средних!)."""
    count = sum(part[0] for part in parts)
    total = sum(part[1] for part in parts)
    passed = sum(part[2] for part in parts)
    return count, total, passed, total / count if count else 0.0


def run(blocks, function, pool=None, workers=2):
    if pool is None:
        parts = list(map(function, blocks))
    else:
        with pool(max_workers=workers) as executor:
            parts = list(executor.map(function, blocks))
    return combine(parts)


def measure(blocks, function, pool=None, workers=2):
    durations = []
    for _ in range(3):
        started = perf_counter()
        result = run(blocks, function, pool, workers)
        durations.append(perf_counter() - started)
    return result, median(durations), durations


def main():
    random = Random(13)
    grades = [random.randrange(101) for _ in range(200_000)]
    blocks = [grades[i:i + 25_000] for i in range(0, len(grades), 25_000)]
    cases = [
        ('CPU последовательно', summarize, None),
        ('CPU процессы', summarize, ProcessPoolExecutor),
        ('I/O последовательно', load_and_summarize, None),
        ('I/O потоки', load_and_summarize, ThreadPoolExecutor),
    ]
    expected = run(blocks, summarize)
    for title, function, pool in cases:
        for workers in ((1, 2, 4) if pool else (1,)):
            result, seconds, all_times = measure(blocks, function, pool, workers)
            assert result == expected
            times = ', '.join(f'{t:.4f}' for t in all_times)
            print(f'{title} | workers={workers} | {result} | '
                  f'медиана {seconds:.4f} с | замеры: {times}')


if __name__ == '__main__':
    main()
