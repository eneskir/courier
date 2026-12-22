"""Finding secret-like text before it reaches the brain.

Known key formats and private key headers are caught; so are assignments such as password=... and
long random-looking strings. Free prose can still hide a secret no pattern knows, so this is a net,
not a guarantee; the tool blocks also tell the AI never to write secrets.
"""

import bisect
import math
import re
import string
from collections import Counter
from dataclasses import dataclass

ENTROPY_MIN_LENGTH = 32
ENTROPY_MARGIN_BITS = 0.45
SHOWN_PREFIX = 4
SHOWN_PREFIX_MIN_LENGTH = 16

_PATTERNS = (
    ("private-key", re.compile(r"-----BEGIN (?:[A-Z0-9]{1,20} ){0,4}PRIVATE KEY-----")),
    ("anthropic-key", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("openai-key", re.compile(r"sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{20,}")),
    ("github-token", re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("gitlab-token", re.compile(r"glpat-[A-Za-z0-9_-]{20,}")),
    ("huggingface-token", re.compile(r"hf_[A-Za-z0-9]{30,}")),
    ("aws-access-key", re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}")),
    ("google-api-key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("slack-token", re.compile(r"(?:xox[abcdeoprs]|xapp)-[A-Za-z0-9-]{10,}")),
    ("slack-webhook", re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/_-]+")),
    # The password in scheme://user:password@host; only the password is masked.
    ("url-password", re.compile(r"[A-Za-z][A-Za-z0-9+.-]{0,20}://[^/?#\s:@]*:(?P<value>[^/?#\s@]+)@")),
)
# "sk-" glued to a word ("task-1234-update-docs", "mask-sensitive-information") is a key only when one
# of its parts mixes letters and digits, as real keys do.
_SK_PATTERNS = frozenset({"anthropic-key", "openai-key"})
# Only a known format's fixed prefix (ghp_, AKIA) is worth showing; a password's first letters are not.
_NO_PREFIX = frozenset({"assignment", "url-password"})
# "/" separates path and URL segments, which are words, not secrets.
_CANDIDATE = re.compile(r"[A-Za-z0-9+=_-]{%d,}" % ENTROPY_MIN_LENGTH)

# Assignments are found from their ":" or "=", reading the key name backwards and the value forwards
# within bounds, so a 64 KiB line scans in linear time.
_SEPARATOR = re.compile(r"[:=]")
_SPACE = re.compile(r"\s")
_LINE_END = re.compile(r"[\r\n]")
NAME_MAX = 80
_NAME_CHARS = frozenset(string.ascii_letters + string.digits + "_.-" + "çğıöşüÇĞİÖŞÜ")
VALUE_MAX = 512
# A key name ends in a key word, so max_tokens, token_count and tokenizer are not key names. Long words
# may be glued to a prefix (authToken, DBPASSWORD); short ones need a separator (DB_PASS).
_PASSWORD_NAME = re.compile(r"(?i)(?:password|passwd|passphrase|secret|secret[_-]?(?:access[_-]?)?key|private[_-]?key"
                            r"|(?:^|[_.-])(?:pass|pwd))\Z")
# The shell's working-directory variables hold a folder name or path of any shape, never a password.
# Turkish password words with their possessive endings (şifrem, wifi_sifresi, parolanız), also typed without
# Turkish letters; şifreleme (encryption), parolasız (without a password) and deşifre (transcript) are not.
_TURKISH_PASSWORD_NAME = re.compile(r"(?:^|[_.-])(?:[şs][iı]fre(?:[mn]|s[iı]|ler[iı]|m[iı]z|n[iı]z)?"
                                    r"|parola(?:[mn]|s[ıi]|lar[ıi]|m[ıi]z|n[ıi]z)?)\Z")
_SHELL_DIRECTORIES = frozenset({"PWD", "OLDPWD"})
_TOKEN_NAME = re.compile(r"(?i)(?:token|api[_-]?key|(?:access|account)[_-]?key|credentials?|(?:^|[_.-])auth)\Z")
_PLACEHOLDER = re.compile(r"\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|\$\{\{.*\}\}|\$\(.*\)|%[A-Za-z_][A-Za-z0-9_]*%"
                          r"|<[^<>]*>|\{\{.*\}\}|\[[^\[\]]*\]|[*xX.\-_ \u2022\u25cf]+")
# Words of letters with prose punctuation between them are a state or a sentence ("expired", "not_found",
# "read-only", "readOnly", "güncellendi", "kept in the vault, not here"), unless their capitals are mixed
# in like a random string's.
_WORD_SEPARATORS = re.compile(r"[ _.,;:'!?()/\-]+")
# The parts of a structured word (release-2026, retries=3, utf8mb4_bin).
# A hash or address, also after one letter or 0x: g4071bdc in git describe output, 0x1f2e.
_HEX_WORD = re.compile(r"(?:[A-Za-z]|0[xX])?(?:[0-9a-f]+|[0-9A-F]+)")
# A file path: from ~/, ./ or .\\, ../, a drive, \\\\server, $HOME/ or %USERPROFILE%\\, from / with a second part, or relative to a file with
# an extension; each part must also read as words (see _path).
_FILE_PATH = re.compile(
    r"(?:~/|\.\.?[\\/]|[A-Za-z]:[\\/]|\\\\|\$\{?[A-Za-z_]\w*\}?[\\/]|%[A-Za-z_]\w*%[\\/])[\w.~ -]+(?:[\\/][\w.~ -]*)*"
    r"|/[\w.~ -]+(?:[\\/][\w.~ -]*)+"
    r"|[\w.~ -]+(?:[\\/][\w.~ -]+)*[\\/][\w~ -]*\.[A-Za-z0-9]+"
)
# The letters of a path part by case (u upper, l lower or caseless): small letters, then capitalized words of 3 or
# more letters, maybe ending in an acronym (appdata, AppData, OpenVPN, KEYS, Me).
_PATH_CASE = re.compile(r"l*(?:ul{2,})*u*|ul")
# Digits in a path part: at its start or end (1Password, 2fa, ed25519), or between letter runs of 3 or more
# (oauth2proxy).
_PATH_DIGITS = re.compile(r"(\d*)(\D+(?:\d+\D{3,})*)?(\d*)")
_PATH_VARIABLE = re.compile(r"\A(?:\$\{?\w+\}?|%\w+%)")
_PATH_SHORT_CASE = re.compile(r"[A-Z0-9]*[a-z0-9]*")
_PATH_EXTENSION = re.compile(r"\.[A-Za-z0-9]+\Z")
_PATH_SEPARATORS = re.compile(r"[\\/._~: -]+")
_ALNUM_RUNS = re.compile(r"[^\W_]+")
# A link without user:password@ before its host ("Reset password: https://example.com/@team") is not a secret;
# a token in its query string is found by its own "=".
_URL = re.compile(r"[A-Za-z][A-Za-z0-9+.-]{0,20}://(?![^/?#\s@]*:[^/?#\s@]*@)\S+")
_LINK_QUERY = re.compile(r"[?#]")
# A shell expansion with a default: ${NAME:-x}, ${NAME:=x}, ${NAME:?x}, ${NAME:+x} or the same without ":".
_EXPANSION = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]{0,80}:?[-=?+]")
# A default holds plain text and ${NAME} references; nested defaults are expanded first.
_DEFAULT = re.compile(_EXPANSION.pattern + r"(?P<default>(?:[^{}]|\$\{[A-Za-z_][A-Za-z0-9_]*\})*)\}")
# YAML node properties before a value: tags (!vault, !!str) and anchors (&name), in any order.
_YAML_TAG = re.compile(r"(?:(?:![^\s]*|&[^\s]+)(?:[ \t]+|(?=[\r\n])|\Z))+")
_BLOCK_HEADER = re.compile(r"[|>][-+0-9]*[ \t]*(?:#|\Z)")
_WRAPPERS = "()[]*_`\"'"
# A YAML value ends at a " #" comment, or at & or ; before another name= (a chain of assignments).
_NEXT_KEY = re.compile(r"[%s]{1,%d}=" % (re.escape("".join(sorted(_NAME_CHARS))), NAME_MAX))
_VALUE_STOP = re.compile(r"\s#|[&;](?=%s)" % _NEXT_KEY.pattern)
_QUERY_VALUE = re.compile(r"[^&;#\s]*")
_JSON_SCALAR = re.compile(r"[^\s,}\]]*")
# Template syntax that ends the value, such as <your key> or ${{ secrets.X }}; ${USER}abc is not one.
_TEMPLATES = (("${{", "}}"), ("{{", "}}"), ("${", "}"), ("$(", ")"), ("<", ">"))
_TRAILING_PUNCTUATION = ".,;:!?)]}`\"'"
# What may open a value without belonging to it ("x", 'x', `x`, (x)); a leading dot (./x) belongs to it.
_OPENERS = "\"'`("
# Closing structure after a value ({"token":"x"}, a list, a sentence comma), not part of its length.
_CLOSERS = ",)]}`\"'"
# Passwords can be short; a token value must be long, so token=OAuth2 is a setting, not a token.
PASSWORD_MIN = 4
TOKEN_MIN = 16
DIGITS_MIN = 8
PHRASE_WORD_MIN = 8
RANDOM_SWITCHES = 4
PATH_SHORT_PART = 4


@dataclass(frozen=True)
class Finding:
    field: str
    pattern: str
    masked: str


class SecretFound(ValueError):
    """Secret-like text in a value about to be stored; the message is masked."""

    def __init__(self, finding):
        super().__init__(f"secret-like text ({finding.pattern}) in {finding.field}: {finding.masked}")
        self.finding = finding


def _mixes(text):
    return any(c.isdigit() for c in text) and any(c.isalpha() for c in text)


def _entropy(text):
    counts = Counter(text)
    return -sum(n / len(text) * math.log2(n / len(text)) for n in counts.values())


def _random_looking(token):
    """Mixed letters and digits, with nearly the entropy a random string of 62 symbols has at this length."""
    expected = math.log2(62) - 61 / (2 * len(token) * math.log(2))
    return _mixes(token) and _entropy(token) >= expected - ENTROPY_MARGIN_BITS


def _turkish_password_name(name):
    # İ lowercases to i plus a combining dot in Python; Turkish capitals are mapped by hand.
    return _TURKISH_PASSWORD_NAME.search(name.replace("İ", "i").replace("I", "ı").lower()) is not None


def _key_name_before(text, separator):
    """(name, quoted, start) of the key name ending just before a separator, past a quote and spaces."""
    end = separator
    while end > 0 and text[end - 1] in " \t":
        end -= 1
    quoted = end > 0 and text[end - 1] in "\"'"
    if quoted:
        end -= 1
    start = end
    while start > 0 and end - start < NAME_MAX and text[start - 1] in _NAME_CHARS:
        start -= 1
    return text[start:end], quoted, start


def _next_at(positions, index, default):
    found = bisect.bisect_left(positions, index)
    return positions[found] if found < len(positions) else default


def _is_template(text, start):
    """Whether the value at start is template syntax that closes before the value ends."""
    if _EXPANSION.match(text, start):
        return False
    for opener, closer in _TEMPLATES:
        if text.startswith(opener, start):
            close = text.find(closer, start + len(opener), start + VALUE_MAX)
            if close < 0:
                return False
            after = close + len(closer)
            while after < len(text) and text[after] in _TRAILING_PUNCTUATION:
                after += 1
            return after >= len(text) or text[after].isspace()
    return False


def _shell_word(text, start, limit):
    """(end, value, free) of a shell-like word: quoted pieces with escapes, joined pieces, \\ escapes.

    free counts the value's last characters that stood unquoted and unescaped: only they can be
    structure ({"token":"x"} or a sentence comma) rather than part of the value.
    """
    value, free, i = [], 0, start
    while i < limit:
        c = text[i]
        close = text.find("}", i + 2, limit) if text.startswith("${", i) else -1
        if close >= 0:
            value.append(text[i:close + 1])
            free, i = free + close + 1 - i, close + 1
        elif c == "\\" and i + 1 < limit and text[i + 1] not in "\r\n":
            value.append(text[i + 1])
            free, i = 0, i + 2
        elif c in "\"'":
            i += 1
            while i < limit and text[i] != c and text[i] not in "\r\n":
                if text[i] == "\\" and c == '"' and i + 1 < limit:
                    i += 1
                value.append(text[i])
                free, i = 0, i + 1
            if i >= limit or text[i] != c:
                break
            i += 1
        elif c.isspace() or (c in "&;" and _NEXT_KEY.match(text, i + 1, limit)):
            # "&" or ";" before another name= ends the value: a query string or a chain of assignments.
            break
        else:
            value.append(c)
            free, i = free + 1, i + 1
    return i, "".join(value), free


def _closes(text, start, limit):
    """Whether the quote at start closes on the same line; an unclosed one ('"password:" and ...') is prose."""
    line = _LINE_END.search(text, start + 1, limit)
    return text.find(text[start], start + 1, line.start() if line else limit) >= 0


def _json_string(text, start, limit):
    """(end, value) of the quoted string at start, with backslash escapes."""
    quote, value, i = text[start], [], start + 1
    while i < limit and text[i] != quote:
        if text[i] == "\\" and i + 1 < limit:
            i += 1
        value.append(text[i])
        i += 1
    return min(i + 1, limit), "".join(value)


class _Positions:
    """Where whitespace, line ends and value stops are in a text, found once, looked up by bisect."""

    def __init__(self, text):
        self.spaces = [m.start() for m in _SPACE.finditer(text)]
        self.line_ends = [m.start() for m in _LINE_END.finditer(text)]
        self.stops = [m.start() for m in _VALUE_STOP.finditer(text)]


def _expansion_default(text, start):
    """The default starting at start in ${NAME:-default}, up to its closing brace; None if unclosed."""
    close = text.find("}", start, start + VALUE_MAX)
    if close < 0:
        return None
    return (start, close, text[start:close], close - start, None) if close > start else ()


def _joins(word):
    """Whether a word joins the next one: a backslash, a double quote, or a single quote that is no apostrophe."""
    for i, c in enumerate(word):
        if c == "\\" or c == '"':
            return True
        if c == "'" and not (0 < i < len(word) - 1 and word[i - 1].isalpha() and word[i + 1].isalpha()):
            return True
    return False


def _expand_defaults(value):
    """value with each ${NAME:-default} replaced by its default, nested ones from the inside out."""
    while True:
        expanded = _DEFAULT.sub(lambda m: m.group("default"), value)
        if expanded == value:
            return value
        value = expanded


def _value_after(text, position, separator, json_key, query, at):
    """(start, end, value, free, sentence) of the value after a separator, or None for none or a template.

    After a quoted key and ":" (JSON) an unquoted value is a scalar ending at , } ] or a space. After
    "=", or a quote, the value is a shell-like word. Otherwise an unquoted value after ":" (YAML) runs
    to the end of the line or a " #" comment; sentence is whether it has several words.
    At most VALUE_MAX characters are read; a longer value is masked to its end.
    """
    if query and separator == "=":
        # A link's query parameter (?password=x&lang=en#help) ends at &, ;, # or a space, even right away.
        end = _QUERY_VALUE.match(text, position, min(len(text), position + VALUE_MAX)).end()
        return (position, end, text[position:end], end - position, None) if end > position else None
    start = position
    while start < len(text) and text[start] in " \t":
        start += 1
    if start >= len(text) or text[start] in "\r\n" or _is_template(text, start):
        return None
    if start > position and text[start] == "#":
        # An empty value followed by a comment (password: #TODO set in CI).
        return None
    limit = min(len(text), start + VALUE_MAX)
    tag = _YAML_TAG.match(text, start, _next_at(at.line_ends, start, len(text))) if separator == ":" else None
    if tag:
        # A YAML tag or anchor (!vault, &name) is not the value; a block header after it (|, >-) puts the value on
        # the next lines. A quoted value after it is read as quoted.
        line_end = _next_at(at.line_ends, start, len(text))
        if tag.end() >= line_end or _BLOCK_HEADER.match(text, tag.end(), line_end) or text.startswith("#", tag.end()):
            return None
        start, limit = tag.end(), min(len(text), tag.end() + VALUE_MAX)
        if _is_template(text, start):
            return None
    if separator == ":" and json_key and text[start] not in "\"'":
        end = _JSON_SCALAR.match(text, start, limit).end()
        return (start, end, text[start:end], end - start, None) if end > start else None
    if separator == ":" and json_key and _closes(text, start, limit):
        # A JSON string ends at its closing quote; what follows is the next field, not more of the value.
        end, value = _json_string(text, start, limit)
        return start, end, value, 0, None
    if separator == ":" and (text[start] not in "\"'" or not _closes(text, start, limit)):
        line_end = _next_at(at.line_ends, start, len(text))
        end = min(line_end, limit)
        value = text[start:min(end, _next_at(at.stops, start, line_end))].rstrip()
        if end == limit and limit < line_end:
            end = line_end
        return (start, end, value, len(value), len(value.split(None, 1)) > 1) if value else None
    end, value, free = _shell_word(text, start, limit)
    if end >= limit and limit < len(text):
        end = _next_at(at.spaces, limit, len(text))
    return (start, end, value, free, None) if value else None


def _credential_word(word, minimum):
    """A link's #fragment that looks like a credential rather than a section name."""
    word = word.strip(_TRAILING_PUNCTUATION + "`(")
    if len(word) < max(PHRASE_WORD_MIN, minimum) or _PLACEHOLDER.fullmatch(word) or _link(word):
        return False
    # Split at every non-alphanumeric, so [hash], **hash** and [hash](../commit/hash) are read as the hash.
    return any(_random_part(part) for part in _ALNUM_RUNS.findall(word))


def _random_part(part):
    """Whether a part looks random: letters and digits alternate at least four times. Python3, utf8mb4,
    Win32API, OAuth2PKCE and hex hashes (also g4071bdc in git describe output) are ordinary terms; casing tells nothing, since Base64URL
    and a random abCdEF12 are cased alike."""
    if _HEX_WORD.fullmatch(part):
        return False
    digits = [c.isdigit() for c in part]
    return sum(a != b for a, b in zip(digits, digits[1:])) >= RANDOM_SWITCHES


def _strip_free(value, free, characters):
    """value without the trailing characters in characters, taking only from its free tail."""
    end = len(value)
    while end > len(value) - free and value[end - 1] in characters:
        end -= 1
    return value[:end]


def _plain_word(word):
    """Letters cased like a word: all lower, all upper, or humps (readOnly, OAuth, XMLHttpRequest).

    In humps every run of capitals ends just before a small letter, so yflJE is not a word.
    """
    if not word.isalpha():
        return False
    if word.islower() or word.isupper():
        return True
    i = 0
    while i < len(word):
        if word[i].isupper():
            end = i
            while end < len(word) and word[end].isupper():
                end += 1
            if end == len(word) or not word[end].islower():
                return False
            i = end
        else:
            i += 1
    return True


def _plain(value):
    """Words joined by prose punctuation; a sentence of two or more words may end in . ! or ?."""
    # "(disabled)" and "**redacted**" are a word dressed as a state.
    words = _WORD_SEPARATORS.split(value.strip().strip(_WRAPPERS))
    if len(words) > 2 and words[-1] == "" and value[-1] in ".!?":
        words.pop()
    return all(_plain_word(word) for word in words)


def _link(word):
    """A link without user:password@, bare or as Markdown [text](link) with plain text.

    A Markdown target may also be a repository file: its path, before ? or #, has a slash or a dot
    (../docs/reset(v2).md) or is a plain word (README); or a section of this page (#reset-password)
    whose name does not look like a credential.
    """
    head, mark, target = word.rpartition("](")
    if mark:
        head = head.lstrip("[")
        if head and not _plain(head):
            return False
        target = target[:-1] if target.endswith(")") else target
        path = _LINK_QUERY.split(target, 1)[0]
        if not path:
            return len(target) > 1 and not _credential_word(target[1:], PASSWORD_MIN)
        return bool(_URL.fullmatch(target) or "/" in path or "." in path or _plain(path))
    return bool(_URL.fullmatch(word))


def _path(value):
    """A file path whose parts read as words with few digits (~/.ssh/id_ed25519, AppData, 1Password)."""
    if _PATH_EXTENSION.search(value):
        # A file name may hold + * @ [ ] : (localhost+2-key.pem, *.example.com.key, [::1].key); base64 never ends in
        # an extension. A drive's colon stays.
        drive = 2 if value[1:2] == ":" else 0
        value = value[:drive] + re.sub(r"[+*@\[\]:]", "-", value[drive:])
    if not _FILE_PATH.fullmatch(value):
        return False
    return all(_path_piece(piece) for piece in _PATH_SEPARATORS.split(_PATH_VARIABLE.sub("", value, count=1)))


def _path_piece(piece):
    """Letters cased like a word (çağrı, AppData, KEYS, or caseless as in 開発) with digits only where _PATH_DIGITS
    allows them (1Password, ed25519, oauth2proxy)."""
    if len(piece) <= PATH_SHORT_PART and _PATH_SHORT_CASE.fullmatch(piece):
        # k8s, i18n, X509, IPv6: too short to hold a secret.
        return True
    match = _PATH_DIGITS.fullmatch(piece)
    if not match:
        return False
    return all(letters.isalpha() and _PATH_CASE.fullmatch("".join("u" if c.isupper() else "l" for c in letters))
               for letters in re.split(r"\d+", match.group(2) or "") if letters)


def _secret_value(value, free, minimum):
    trimmed = _strip_free(value, free, _TRAILING_PUNCTUATION)
    if not trimmed or _plain(trimmed) or _link(trimmed) or _path(trimmed):
        return False
    if _PLACEHOLDER.fullmatch(value) or _PLACEHOLDER.fullmatch(trimmed):
        return False
    measured = _strip_free(value, free, _CLOSERS)
    if measured.isdigit():
        return len(measured) >= max(DIGITS_MIN, minimum)
    return len(measured) >= minimum


def _assignments(text):
    at, covered = None, 0
    for match in _SEPARATOR.finditer(text):
        if match.start() < covered:
            # Inside a value already found: it is masked whole, so nothing in it needs reading again.
            continue
        name, json_key, name_start = _key_name_before(text, match.start())
        query = name_start > 0 and text[name_start - 1] in "?&;"
        if (_PASSWORD_NAME.search(name) or _turkish_password_name(name)) and name not in _SHELL_DIRECTORIES:
            minimum = PASSWORD_MIN
        elif _TOKEN_NAME.search(name):
            minimum = TOKEN_MIN
        else:
            continue
        at = at or _Positions(text)
        found = None
        inside_expansion = match.group() == ":" and text.startswith("${", name_start - 2) and name_start >= 2
        if inside_expansion:
            # Inside ${PASSWORD:-default}: the default belongs to the password.
            found = _expansion_default(text, match.end() + (text[match.end():match.end() + 1] in ("-", "=", "?", "+")))
        if found is None:
            found = _value_after(text, match.end(), match.group(), json_key, query, at)
        if not found:
            continue
        start, end, value, free, sentence = found
        # ${OTHER:-default} stands for its default when OTHER is unset, so the value is judged with it.
        value = _expand_defaults(value)
        free = min(free, len(value))
        if not value.strip():
            continue
        # Several unquoted words after ":" are prose: no shape tells "hunter2x enabled" from "OAuth2 enabled",
        # so a sentence is not judged; joined words (ab\ 12345, ab" 12345") are, below.
        secret = not sentence and _secret_value(value, free, minimum)
        # ab\ 12345, ab" 12345" or ab\&mode=x after ":" joins into one value, as in a shell
        # assignment; a quote right before the key ("password: x", ...) opens a quotation the value's quote
        # closes instead.
        enclosed = name_start > 0 and text[name_start - 1] in "\"'"
        if not secret and match.group() == ":" and not (json_key or enclosed or inside_expansion):
            first_end = min(_next_at(at.spaces, start, len(text)), start + VALUE_MAX)
            if _joins(text[start:first_end]):
                word_end, word, word_free = _shell_word(text, start, min(len(text), start + VALUE_MAX))
                secret = _secret_value(_expand_defaults(word), min(word_free, len(word)), minimum)
                end = max(end, word_end)
        if secret:
            # A path as written (\\server\share\k.pem) is a path, even where a shell would read its backslashes.
            written = text[start:_next_at(at.spaces, start, len(text))].rstrip(_TRAILING_PUNCTUATION).lstrip(_OPENERS)
            secret = not _path(written)
        if secret:
            covered = end
            yield start, end, "assignment"


def _pattern_spans(text):
    for name, pattern in _PATTERNS:
        for match in pattern.finditer(text):
            glued = match.start() > 0 and text[match.start() - 1].isalnum()
            if name in _SK_PATTERNS and glued and not any(len(part) >= 8 and _mixes(part) for part in match.group().split("-")):
                continue
            group = "value" if "value" in pattern.groupindex else 0
            yield match.start(group), match.end(group), name


def _matches(text):
    """(start, end, pattern name) for each secret-like span; overlapping spans are merged."""
    spans = list(_assignments(text)) + list(_pattern_spans(text))
    spans += [(m.start(), m.end(), "high-entropy") for m in _CANDIDATE.finditer(text) if _random_looking(m.group())]
    spans.sort(key=lambda span: (span[0], -span[1]))
    merged = []
    for start, end, name in spans:
        if merged and start < merged[-1][1]:
            # An assigned value inside the merged span keeps the whole span free of any shown prefix.
            kept = merged[-1][2] if merged[-1][2] in _NO_PREFIX or name not in _NO_PREFIX else name
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]), kept)
        else:
            merged.append((start, end, name))
    return merged


def _mask(secret, pattern):
    """A known format's prefix (such as ghp_) only when it leaves most of the secret hidden."""
    if pattern in _NO_PREFIX or len(secret) < SHOWN_PREFIX_MIN_LENGTH:
        return "****"
    return secret[:SHOWN_PREFIX] + "****"


def scan(field, text):
    """Findings for one stored value, masked so the secret never appears in output."""
    return [Finding(field, name, _mask(text[start:end], name)) for start, end, name in _matches(text)]


def refuse(values):
    """Raise SecretFound for the first secret-like text in (field, value) pairs."""
    for field, value in values:
        for finding in scan(field, value):
            raise SecretFound(finding)


def redact(text):
    """text with every secret-like span masked; mask first, then shorten."""
    for start, end, name in reversed(_matches(text)):
        text = text[:start] + _mask(text[start:end], name) + text[end:]
    return text
