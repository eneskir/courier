"""Reading stored JSON strictly: anything the standard parser would accept loosely is an error."""

import json


class JsonError(ValueError):
    """The text is not JSON this tool could have written."""


def _unique_pairs(pairs):
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise JsonError("duplicate key")
    return dict(pairs)


def _no_constant(name):
    raise JsonError(f"{name} is not a JSON number")


def loads(text):
    """Parse text, rejecting duplicate keys, NaN and Infinity, numbers or nesting too large to read,
    and strings that are not valid Unicode (such as an unpaired surrogate)."""
    try:
        data = json.loads(text, object_pairs_hook=_unique_pairs, parse_constant=_no_constant)
    except JsonError:
        raise
    except json.JSONDecodeError as error:
        raise JsonError(f"not JSON: {error.msg}") from None
    except (ValueError, RecursionError) as error:
        raise JsonError(f"unreadable value ({type(error).__name__})") from None
    stack = [data]
    while stack:
        value = stack.pop()
        if isinstance(value, dict):
            stack.extend(value)
            stack.extend(value.values())
        elif isinstance(value, list):
            stack.extend(value)
        elif isinstance(value, str):
            try:
                value.encode("utf-8")
            except UnicodeEncodeError:
                raise JsonError("text is not valid Unicode") from None
    return data
