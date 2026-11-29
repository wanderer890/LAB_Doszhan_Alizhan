"""Лабораторная работа 12. Асинхронный конвейер producer -> queue -> consumer."""
import asyncio
import time
from collections.abc import Awaitable, Callable

SENTINEL = object()

records = [
    {'student': 'Алия', 'grade': 85},
    {'student': 'Дамир', 'grade': 54},
    {'student': 'Руслан', 'grade': 78},
    {'student': '', 'grade': 91},
    {'student': 'Мадина', 'grade': 105},
]


async def producer(queue: asyncio.Queue, data: list[dict],
                   consumers: int = 2, delay: float = 0.15,
                   verbose: bool = True) -> None:
    """Кладет записи в очередь, затем по одному SENTINEL на потребителя."""
    for record in data:
        await asyncio.sleep(delay)  # имитация получения из сервиса
        await queue.put(record)
        if verbose:
            print('Получено:', record)
    for _ in range(consumers):
        await queue.put(SENTINEL)


def validate(record: dict) -> None:
    """Проверяет имя студента и диапазон оценки 0..100."""
    student = str(record.get('student', '')).strip()
    grade = record.get('grade')
    if not student:
        raise ValueError('Не указано имя')
    if (isinstance(grade, bool) or not isinstance(grade, (int, float))
            or not 0 <= grade <= 100):
        raise ValueError('Оценка должна быть от 0 до 100')


async def process(record: dict) -> dict:
    """Имитирует сохранение, проверяет запись и определяет статус."""
    await asyncio.sleep(0.25)  # имитация сохранения
    validate(record)
    grade = record['grade']
    return {**record, 'status': 'зачет' if grade >= 60 else 'незачет'}


async def consumer(
    name: str,
    queue: asyncio.Queue,
    results: list[dict],
    errors: list[str],
    processor: Callable[[dict], Awaitable[dict]] = process,
    timeout: float = 2.0,
    verbose: bool = True,
) -> None:
    """Берет элементы из очереди; task_done вызывается для каждого."""
    while True:
        item = await queue.get()
        try:
            if item is SENTINEL:
                if verbose:
                    print(name, 'завершен')
                return
            try:
                async with asyncio.timeout(timeout):
                    result = await processor(item)
                results.append(result)
                if verbose:
                    print(name, 'обработал', result)
            except ValueError as error:
                errors.append(f'{item}: {error}')
            except TimeoutError:
                errors.append(f'{item}: превышено время ожидания')
        finally:
            queue.task_done()


async def run_pipeline(
    data: list[dict],
    maxsize: int = 3,
    consumers: int = 2,
    processor: Callable[[dict], Awaitable[dict]] = process,
    timeout: float = 2.0,
    verbose: bool = True,
) -> dict:
    """Запускает конвейер и возвращает статистику."""
    queue: asyncio.Queue = asyncio.Queue(maxsize=maxsize)
    results: list[dict] = []
    errors: list[str] = []
    started = time.perf_counter()

    workers = [
        asyncio.create_task(consumer(f'worker-{i}', queue, results, errors,
                                     processor, timeout, verbose))
        for i in range(1, consumers + 1)
    ]
    await producer(queue, data, consumers, verbose=verbose)
    await queue.join()
    await asyncio.gather(*workers)

    average = (sum(item['grade'] for item in results) / len(results)
               if results else 0.0)
    return {
        'results': results,
        'errors': errors,
        'processed': len(results),
        'average': average,
        'elapsed': time.perf_counter() - started,
    }


async def main() -> None:
    stats = await run_pipeline(records)
    print(f"Обработано: {stats['processed']}")
    print(f"Ошибок: {len(stats['errors'])}")
    print(f"Средний балл: {stats['average']:.2f}")
    print(f"Время: {stats['elapsed']:.2f} с")
    for error in stats['errors']:
        print('Ошибка:', error)


if __name__ == '__main__':
    asyncio.run(main())
