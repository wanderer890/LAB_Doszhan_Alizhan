"""Регистрация на ограниченное число мест с Lock."""
from concurrent.futures import ThreadPoolExecutor
from threading import Lock


def register_students(count=20, seats=5, workers=4):
    """Возвращает (успешных регистраций, осталось мест)."""
    remaining = seats
    lock = Lock()

    def register(student):
        nonlocal remaining
        with lock:  # проверка и уменьшение — одна критическая секция
            if remaining == 0:
                return student, False
            remaining -= 1
            return student, True

    with ThreadPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(register, range(count)))
    accepted = sum(success for _, success in results)
    return accepted, remaining


def main():
    accepted, remaining = register_students()
    assert accepted == 5 and remaining == 0
    print('Зарегистрировано:', accepted)
    print('Осталось мест:', remaining)


if __name__ == '__main__':
    main()
