"""Public labels, accepted source extensions and admin switches keyed by executor ID."""
from typing import NamedTuple


class Language(NamedTuple):
    label: str
    extension: str
    switch: str


REGISTRY = {
    "CPP17": Language("C++17 (GCC 12)", ".cpp", "cpp17"),
    "CPP03": Language("C++03 (GCC 12)", ".cpp", "cpp17"),
    "CPP11": Language("C++11 (GCC 12)", ".cpp", "cpp17"),
    "CPP14": Language("C++14 (GCC 12)", ".cpp", "cpp17"),
    "CPP20": Language("C++20 (GCC 12)", ".cpp", "cpp17"),
    "CPP23": Language("C++23 (GCC 12, hỗ trợ một phần)", ".cpp", "cpp17"),
    "PY3": Language("Python 3.12", ".py", "python3"),
    "C11": Language("C11 (GCC 12)", ".c", "c11"),
    "JAVA": Language("Java 17", ".java", "java"),
    "RUST": Language("Rust 2021", ".rs", "rust"),
    "PAS": Language("Pascal (Free Pascal)", ".pas", "pascal"),
}
LANGUAGES = {code: lang.label for code, lang in REGISTRY.items()}
LEGACY = ["CPP17", "PY3"]
