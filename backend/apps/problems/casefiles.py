"""Persist immutable, content-addressed test data outside Django JSON fields."""
import hashlib
import os
from contextlib import contextmanager
from copy import deepcopy
from tempfile import NamedTemporaryFile

from django.core.exceptions import ValidationError

from judge_bridge.cases import (
    FIELDS, INLINE_BUDGET, SMALL_FIELD, blob_path, checked_blob, validate_tests,
)


@contextmanager
def _validation_errors():
    try:
        yield
    except (OSError, RuntimeError, UnicodeError) as exc:
        raise ValidationError("Không thể đọc hoặc lưu dữ liệu test hợp lệ.") from exc
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc


def _store(text, sample):
    data = text.encode()
    ref = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    path = blob_path(ref, sample)
    try:
        checked_blob(ref, sample)
    except FileNotFoundError:
        # Link only complete files and never replace a previous revision, even
        # when concurrent imports of the same bytes race to publish a file.
        with NamedTemporaryFile(dir=path.parent, delete_on_close=False) as temp:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
            temp.close()
            try:
                os.link(temp.name, path)
            except FileExistsError:
                checked_blob(ref, sample)
    return ref


def validate_problem_tests(tests):
    with _validation_errors():
        return validate_tests(tests)


def prepare_tests(tests):
    """Stage raw and/or previously staged cases. The caller's objects stay unchanged."""
    return _prepare(tests, validate_problem_tests(tests))


def _prepare(tests, sizes):
    with _validation_errors():
        remaining = INLINE_BUDGET
        result = []
        for raw, pair in zip(tests, sizes, strict=True):
            test = deepcopy(raw)
            sample = test.get("sample", False)
            if "files" in test:
                for field in FIELDS:
                    checked_blob(test["files"][field], sample)
            elif sample and max(pair) <= SMALL_FIELD and sum(pair) <= remaining:
                remaining -= sum(pair)
            else:
                test["files"] = {field: _store(test.pop(field), sample) for field in FIELDS}
            result.append(test)
        return result


def problem_tests(tests):
    """Leave original small, untagged exercises editable in the Django admin."""
    sizes = validate_problem_tests(tests)
    if (len(tests) <= 12 and all("origin" not in t and "files" not in t for t in tests)
            and max(map(max, sizes)) <= SMALL_FIELD and sum(map(sum, sizes)) <= INLINE_BUDGET):
        return tests
    return _prepare(tests, sizes)


def read_case(test: dict) -> dict:
    """Hydrate one trusted case. Callers must authorize access before reading."""
    validate_problem_tests([test])
    result = deepcopy(test)
    refs = result.pop("files", None)
    if refs is not None:
        with _validation_errors():
            for field in FIELDS:
                result[field] = checked_blob(refs[field], result.get("sample", False), hydrate=True)
    return result
