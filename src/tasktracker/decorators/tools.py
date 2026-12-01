"""Декораторы логирования, подсчёта вызовов и повторных попыток."""
import functools
from collections.abc import Callable
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def log_calls(func: F) -> F:
    """Печатать аргументы вызова и результат декорируемой функции."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        args_repr = ", ".join(repr(arg) for arg in args)
        kwargs_repr = ", ".join(f"{key}={value!r}" for key, value in kwargs.items())
        all_args = ", ".join(part for part in (args_repr, kwargs_repr) if part)
        print(f"[LOG] Вызов '{func.__name__}' с аргументами ({all_args})")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result!r}")
        return result
    return wrapper  # type: ignore[return-value]


def count_calls(func: F) -> F:
    """Считать количество вызовов функции в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)
    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(times: int = 3) -> Callable[[F], F]:
    """Повторять вызов функции до times раз при возникновении исключения."""
    if times < 1:
        raise ValueError("times должно быть >= 1")
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    print(f"[RETRY] {func.__name__}: попытка {attempt}/{times} завершилась ошибкой: {exc}")
            assert last_exception is not None
            raise last_exception
        return wrapper  # type: ignore[return-value]
    return decorator
