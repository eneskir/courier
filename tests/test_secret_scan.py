import random
import string
import time
import unittest
import uuid

from shared_brain.records import MAX_TEXT_BYTES
from shared_brain.secret_scan import redact, scan

RNG = random.Random(9)


def chars(alphabet, length):
    return "".join(RNG.choice(alphabet) for _ in range(length))


ALNUM = string.ascii_letters + string.digits
UPPER = string.ascii_uppercase + string.digits
# Assembled here so no key-shaped literal is ever committed.
FAKES = {
    "github-token": "gh" + "p_" + chars(ALNUM, 36),
    "openai-key": "sk" + "-proj-" + chars(ALNUM, 40),
    "anthropic-key": "sk" + "-ant-api03-" + chars(ALNUM, 40),
    "aws-access-key": "AK" + "IA" + chars(UPPER, 16),
    "google-api-key": "AI" + "za" + chars(ALNUM, 35),
    "slack-token": "xo" + "xb-" + chars(string.digits, 12) + "-" + chars(ALNUM, 24),
    "private-key": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "assignment": "DB_PASS" + "WORD=" + chars(ALNUM, 12),
    "high-entropy": chars(ALNUM, 40),
}


DIGITAL = chars(string.ascii_lowercase, 2) + chars(string.digits, 12)
NOT_HEX = "ghjkmnpqrstvwxyzGHJKMNPQRSTVWXYZ"


def alternating(length):
    """A random word whose letters and digits alternate, so it looks random wherever it stands."""
    return "".join(RNG.choice(NOT_HEX) if i % 2 == 0 else RNG.choice(string.digits) for i in range(length))
KEY = "PASS" + "WORD"


def seconds_to_scan(text):
    started = time.perf_counter()
    scan("a line added to STATUS.md", text)
    return time.perf_counter() - started


class DetectionTests(unittest.TestCase):
    def test_every_pattern_is_found_at_the_start_middle_and_end_of_a_full_length_note(self):
        for name, fake in FAKES.items():
            filler = "x" * (MAX_TEXT_BYTES - len(fake) - 2)
            for text in [fake + " " + filler, filler[:100] + " " + fake + " " + filler[100:], filler + " " + fake]:
                with self.subTest(pattern=name, at=text.index(fake)):
                    self.assertEqual([f.pattern for f in scan("note text", text)], [name])

    def test_assignment_forms(self):
        value = alternating(14)
        forms = [
            f"password: {value}", f"db_password: {value}", f"PASSWORD={value[:3]}%{value[3:]}",
            f'PASSWORD="{value[:3]} {value[3:]}"', f'"authToken": "{value}{value}"', f"export GITHUB_TOKEN='{value}{value}'",
            f"DB_PASS={value}", f"client_secret = {value}", f"aws_secret_access_key={value}",
            f"password: {chars(string.digits, 12)}", f"PASSWORD=%{value}", f"PASSWORD={value[:5]}",
            f"password:     {value}", f"PASSWORD={value[:3]}'{value[3:]}",
            f"password: {value[:6]}7", "password:" + " " * 33 + value, '{"token":"' + chars("ab12", 201) + '"}',
            '{"password":"ab\\"' + value + '"}', f"export PASSWORD='abc'{value}",
            "PASSWORD=ab\\ " + value, "PASSWORD=Ab3!", "PASSWORD=${USER}" + value,
            "PASSWORD=${USER}." + DIGITAL, f"password: {DIGITAL[:5]} # comment",
            "PASSWORD=ab\\ " + DIGITAL[:5],
            '{"password":"' + DIGITAL + '","retries":3}', "https://example.org/login?password=" + DIGITAL + "&lang=en",
            "https://example.org/login?password=" + DIGITAL + "#help", "password: " + DIGITAL + ";mode=test",
            KEY + "=" + DIGITAL[:6] + "/x",
            "https://example.org/?mode=test;password=" + DIGITAL + "#help",
            "pwd=" + DIGITAL, "DB_PWD=" + DIGITAL, "Pwd: " + DIGITAL,
            "password: [" + DIGITAL + "](https://example.org/reset)", "password: [reset](" + value + ")", "password: [reset](" + value + "#x.y)", "password: [reset](#" + value + ")", "password: ${PASSWORD:-" + value + "}", "password: ${DB_VALUE:-" + value + "}", KEY + "=${OTHER:-" + value + "}",
            KEY + "=${OTHER-" + value + "}", KEY + "=${OTHER:-" + value,
            KEY + "=${OTHER:-}" + value, KEY + "=${OTHER:-disabled}" + value, '"password": "${X:-' + value + '}"',
            "password: ${X:-}" + value, KEY + '="${OTHER:-' + value + '}"',
            "password: !!str " + chr(34) + "ab " + DIGITAL[2:7] + chr(34),
            "password: ab" + chr(92) + " " + DIGITAL[2:7], "password: ab" + chr(34) + " " + DIGITAL[2:7] + chr(34),
            "password: !!str ab" + chr(92) + " " + DIGITAL[2:7], "password: !!str ab" + chr(34) + " " + DIGITAL[2:7] + chr(34),
            "password: ab' " + DIGITAL[2:7] + "'",
            "password: ab" + chr(92) + "&mode=" + DIGITAL[1:6], "password: ab" + chr(34) + "&mode=" + DIGITAL[1:6] + chr(34),
            "password: summer2024",
            "password: ab" + chr(92) + ";mode=" + DIGITAL[1:6], "password: ab" + chr(34) + ";mode=" + DIGITAL[1:6] + chr(34), KEY + "=${OTHER:-${FALLBACK:-" + value + "}}", "password: !!str " + value, "PASSWORD=#" + value,
            "password: yflJE", "PASSWORD=aBcDeF", '{"password":"ab7' + chr(92) + '"x","port":1}',
        ] + [KEY + '="ab7' + end + '"' for end in ")},"] + [KEY + "=ab7" + chr(92) + end for end in ")},"] + [
            KEY + '="abc!"',
        ]
        for text in forms:
            with self.subTest(text=text[:20]):
                findings = scan("note text", text)
                self.assertEqual([f.pattern for f in findings], ["assignment"])
                self.assertNotIn(value[4:], redact(text))

    def test_turkish_password_labels_are_found(self):
        value = alternating(14)
        for label in ["şifre", "şifrem", "Şifreniz", "ŞİFRE", "SIFRE", "wifi_sifresi", "db-parola", "parolam",
                      "Parolası", "şifreleri", "parolanız", "SIFRELERI", "PAROLALARI"]:
            for form in (f"{label}: {value}", f"{label}={value}", f'"{label}": "{value}"'):
                with self.subTest(form=form):
                    self.assertTrue(scan("text", form), form)

    def test_turkish_words_near_password_words_pass(self):
        for text in ["şifreleme: AES256", "parolasız: evet", "deşifre: video12", "desifre: kayit7b",
                     "şifre: değiştirildi", "Şifre: kasada, burada değil", "şifre: yok", "güncellendi: 2026-12-15"]:
            with self.subTest(text=text):
                self.assertEqual(scan("text", text), [], text)

    def test_password_in_a_link_is_found(self):
        self.assertEqual([f.pattern for f in scan("note text", "password: https://dev:" + DIGITAL + "@example.com")],
                         ["assignment"])
        link = "https://abcde:" + DIGITAL + "@example.com/db"
        self.assertEqual([f.pattern for f in scan("note text", link)], ["url-password"])
        self.assertEqual(redact(link), "https://abcde:****@example.com/db")
        long_link = "https://user:" + chars(string.ascii_lowercase, 300) + "@example.org"
        self.assertEqual(redact(long_link), "https://user:****@example.org")

    def test_numeric_json_password_before_other_fields_is_found(self):
        number = "7" + chars(string.digits, 9)
        for text in [f'{{"password": {number}, "active": true}}',
                     f'{{"token": null, "password": {number}, "active": true}}', f"token: abc password: {number}",
                     f'{{"password":{number},"active":false}}']:
            with self.subTest(text=text[:16]):
                self.assertEqual([f.pattern for f in scan("note text", text)], ["assignment"])

    def test_slack_app_and_gitlab_tokens_are_found(self):
        app = "xa" + "pp-1-A" + chars(UPPER, 10) + "-" + chars(string.digits, 13) + "-" + chars("0123456789abcdef", 64)
        for name, fake in (("slack-token", app), ("slack-token", "xo" + "xc-" + chars(string.digits, 12)),
                           ("gitlab-token", "gl" + "pat-" + chars(ALNUM, 20)),
                           ("huggingface-token", "h" + "f_" + chars(string.ascii_letters, 34))):
            with self.subTest(name=name):
                self.assertEqual([f.pattern for f in scan("note text", "use " + fake)], [name])

    def test_names_like_a_hugging_face_token_or_account_key_pass(self):
        for text in ("hf_hub_download fetches a file", "hf_transfer is on", "the account key is in the vault"):
            with self.subTest(text=text):
                self.assertEqual(scan("note text", text), [])
        self.assertEqual([f.pattern for f in scan("note text", "Account" + "Key=" + "abc123" * 3)], ["assignment"])

    def test_aws_key_glued_to_other_letters_is_found(self):
        fake = FAKES["aws-access-key"]
        for text in ["X" + fake, fake + "X"]:
            with self.subTest(text=text[:2]):
                self.assertEqual([f.pattern for f in scan("note text", text)], ["aws-access-key"])

    def test_output_shows_only_a_short_prefix(self):
        fake = FAKES["github-token"]
        finding = scan("note text", f"pushed with {fake} today")[0]
        self.assertEqual(finding.masked, fake[:4] + "****")
        self.assertEqual(redact(f"pushed with {fake} today"), f"pushed with {fake[:4]}**** today")

    def test_assigned_value_never_shows_a_prefix(self):
        value = alternating(14)
        key = "PASS" + "WORD"
        self.assertEqual(scan("note text", f'{key}="{value}"')[0].masked, "****")
        self.assertEqual(scan("note text", f"{key}={value}{value}")[0].masked, "****")

    def test_short_secret_shows_nothing(self):
        short = chars(ALNUM, 5) + "7"
        key = "PASS" + "WORD"
        self.assertEqual(scan("note text", f'{key}="{short}"')[0].masked, "****")
        self.assertEqual(redact(f"{key}={short}"), f"{key}=****")

    def test_letters_only_key_with_a_key_prefix_is_found(self):
        fake = "sk" + "-" + chars(string.ascii_lowercase, 22)
        self.assertEqual([f.pattern for f in scan("tool name", fake)], ["openai-key"])
        glued = "sk" + "-" + chars(ALNUM, 10) + "_" + chars(string.ascii_letters, 10) + "7"
        self.assertEqual([f.pattern for f in scan("note text", "a " * 137 + "a" + glued)], ["openai-key"])
        self.assertEqual(scan("note text", "a " * 137 + "a" + fake), [])

    def test_overlapping_finds_are_masked_together(self):
        fake = FAKES["github-token"]
        text = "password=" + chars(string.ascii_lowercase, 170) + fake
        self.assertNotIn(fake[-10:], redact(text))
        self.assertEqual(len(scan("note text", text)), 1)

    def test_masking_comes_before_shortening(self):
        fake = FAKES["high-entropy"]
        self.assertNotIn(fake[4:10], redact("a" * 50 + " " + fake)[:60])

    def test_yaml_anchors_and_tags_are_not_the_value(self):
        value = alternating(16)
        for props in ["&anchor ", "!!str &anchor ", "&anchor !!str ", "&a &b "]:
            for written in ['"' + value + '"', "'" + value + "'", value]:
                with self.subTest(text="password: " + props + written):
                    self.assertEqual([f.pattern for f in scan("note text", "pass" + "word: " + props + written)], ["assignment"])
        for text in ["password: &anchor disabled", "password: &anchor", "password: *anchor", "password: &anchor |",
                     "password: &anchor <your key>"]:
            with self.subTest(text=text):
                self.assertEqual(scan("note text", text), [])

    def test_a_sentence_after_a_colon_is_not_judged(self):
        value = alternating(14)
        for text in [f"password: {value} for staging", f"password: abc {value}", f"password: set to {value} yesterday",
                     "password: OAuth2 enabled", "password: SHA256 hash", "password: UTF-8 only",
                     "password: UTF-8 encoding required", "password: 1700000000 epoch seconds",
                     "password: redacted by Log4j2Filter", "password: removed from Log4j2Config",
                     "password: disabled for X509v3Certificate authentication"]:
            with self.subTest(text=text):
                self.assertEqual(scan("note text", text), [])

    def test_key_file_paths_are_not_credentials(self):
        win = chr(92)
        for path in ["/etc/ssl/private/server.key", "~/.ssh/id_ed25519", "./id_rsa", "../keys/deploy.pem",
                     "C:" + win + "Users" + win + "Me" + win + "AppData" + win + "a.pem", win * 2 + "srv" + win + "share" + win + "k.pem",
                     "secrets/id_ed25519.pub", "/run/secrets/db_password", "~/Keys/Server2019.pfx", "/home/you/çağrı/anahtar.pem",
                     "C:/Users/you/ŞİFRELER/a.pem", "/home/you/開発/鍵.pem", "/home/you/テスト/server.pem", "/home/you/مطور/مفتاح.pem",
                     "C:/ProgramData/OpenVPN/config/client.key", "/Users/you/OpenSSH/id_rsa", "/Users/you/1Password/keys/client.pem",
                     "/etc/ssl/private/2fa.example.com.key", "/etc/ssl/private/oauth2proxy.key",
                     "/etc/ssl/private/localhost+2-key.pem", "/etc/nginx/ssl/*.example.com.key", "/usr/lib/x86_64/a.so",
                     "$HOME/.ssh/id_ed25519", "${HOME}/.ssh/id_rsa", "%USERPROFILE%" + win + ".ssh" + win + "id_rsa",
                     "/etc/ssl/private/k8s.key", "/srv/i18n/a11y/x509.pem", "." + win + "certs" + win + "server.key",
                     ".." + win + "certs" + win + "server.key", "/etc/ssl/private/IPv6.key", "/etc/ssl/private/[::1].key",
                     "C:/certs/[::1].pem"]:
            for text in ["private_key=" + path, "private_key: " + path, "PASS" + "WORD_FILE=" + path, "pass" + "word: " + path,
                         'private_key="' + path + '"']:
                with self.subTest(text=text):
                    self.assertEqual(scan("note text", text), [])
        for text in ['private_key="/home/you/my keys/server.pem"', "private_key: '/home/you/my keys/server.pem'",
                     "private_key=/home/you/my" + win + " keys/server.pem"]:
            with self.subTest(text=text):
                self.assertEqual(scan("note text", text), [])
        value = alternating(14)
        for text in ["private_key=/" + value + "/" + value, 'private_key="/x/' + value[:6] + " " + value[6:] + '"', "pass" + "word: ./" + value, "private_key: /x9Kq",
                     "pass" + "word: /" + value]:
            with self.subTest(text=text):
                self.assertEqual([f.pattern for f in scan("note text", text)], ["assignment"])

    def test_hashes_in_a_sentence_are_not_credentials(self):
        for _ in range(100):
            sha = chars("0123456789abcdef", RNG.randint(7, 40))
            for text in [f"password: disabled in git describe v1.2.3-12-g{sha}", f"password: disabled at 0x{sha}",
                         f"password: disabled in commit {sha.upper()}"]:
                with self.subTest(text=text):
                    self.assertEqual(scan("note text", text), [])

    def test_ordinary_note_text_passes(self):
        ordinary = [
            "Fixed the header; commit 3fa03ed1b25c4e0f9b5d5f0a2b1c3d4e5f607182 is on main",
            "sha256 " + "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
            "request id " + str(uuid.uuid4()),
            "Read C:/Work/notes-app/shared_brain/secret_scan.py and docs/renaming.md",
            "See https://github.com/example/notes-app/pull/1/files#diff-3fa03ed1b25c4e0f",
            "token budget: 3000; max_tokens = 4096",
            "password: changed yesterday by the user",
            "password=$PASSWORD and api_key=<your key> and secret: ${{ secrets.X }}",
            "The settings_screen_layout_version_two_final widget",
            "token_count=100000, max_tokens=131072, tokenizer=cl100k_base",
            "Added mask-sensitive-information to the logger",
            "secret: kept in the password manager, not here",
            'the schema says "password": "string"',
            "PASSWORD=******** in the example",
            "token=expired, then token=enabled and token=disabled",
            '"secret": "kept in the vault"',
            "auth: OAuth flow",
            "token=not_found after the token=read-only check; token=OAuth2 and api_key=HS256",
            '{"password":"hunter"}', "Closed task-implementauthentication and task-implementauthorization",
            "password: changed yesterday, not today (see the log)",
            "token=12345678 and token=12345678901", '{"token":"OAuth2Client"}', "password=readOnly",
            "password: güncellendi",
            "Reset password: https://example.com/reset", "password: https://example.com/reset",
            "token: OAuth2Client ok", "token: OAuth2Client enabled",
            "Reset password: https://example.com/@team/reset", "password: https://example.com/a?to=dev@example.com",
            "password: https://user@example.com/login",
            'refused plain links after "password:" and token sentences whose word was short',
            "password: (disabled)", "password: **redacted**", "password: GitHub login, then reset",
            "direct password stored as `${secret:<name>}` (see the vault notes)",
            '{"password":null,"active":false}', '{"token": null, "password": "", "active": true}',
            '{"password":"disabled","retries":3}', '{"token":"read-only","version":2}', '{"password":"","port":5432}',
            "https://example.org/reset?password=disabled&lang=en", "password: \u2022\u2022\u2022\u2022\u2022\u2022\u2022\u2022",
            "Merged task-1234-update-documentation into main",
            "password: disabled;mode=test", "password: disabled&lang=en",
            "https://example.org/reset?password=disabled#help", "https://example.org/reset?password=disabled&debug",
            "password: required/optional", "password: set/unset", "password: true/false", "password: enabled/disabled",
            "password: disabled, retries=3", "password: disabled in release-2026",
            "https://example.org/?password=disabled;mode=test",
            "https://example.org/?mode=test;password=disabled#help", "https://example.org/?mode=test;password=disabled&debug",
            "https://example.org/?password= HTTP/2",
            "PWD=/home/you/project", "Build ran with PWD=/home/you/project", "OLDPWD=/tmp/build", "PWD=C:" + chr(92) + "src" + chr(92) + "app",
            "PWD=C:" + chr(92) + "dev" + chr(92) + "app2", 'PWD="C:' + chr(92) + "Program Files" + chr(92) + 'Python312"',
            "password: [Reset](https://example.org/reset)", "password: see [the v2 docs](https://example.org/v2docs/reset).",
            "PWD=" + chr(92) * 2 + "server" + chr(92) + "share", 'PWD="' + chr(92) * 2 + "server" + chr(92) + 'share"',
            "PWD=../app2", "OLDPWD=./build", "PWD=.." + chr(92) + "app2",
            "PWD=src/app2", "PWD=build/v2", "PWD=packages/web2", "PWD=apps/next14", "PWD=src" + chr(92) + "app2",
            "PWD=app2", "PWD=src-v2", 'PWD="My Projects/app2"', 'PWD="Project 2/src"',
            "password: [reset](../docs/reset.md)", "password: [reset](docs/reset.md#steps)", "password: OAuth enabled",
            "token: XMLHttpRequest polling", "password: see [the guide](./SECURITY.md).",
            "password: [reset](../docs/reset.md#reset.password)", "password: [reset](docs/Reset%20Password.md)",
            "password: [reset](docs/reset.md#step:reset)", "password: [reset](guide.html?tab=2)",
            "password: [reset](docs/Reset_(legacy).md)", "password: [reset](./docs/reset(v2).md)", "password: [reset](README)",
            "password: [Reset](#reset-password)", "password: [Reset](#reset)", "password: [steps](#step-2)",
            "password: ${PASSWORD:-disabled}", "password: #TODO set in CI", "password: !vault |", "password: !vault",
            "password: !vault #TODO", "password: ${DB_VALUE:-disabled}", "PASSWORD=${OTHER:-${SECRET_FILE}}",
            KEY + '="${OTHER:-disabled}"', KEY.lower() + ': "${DB_VALUE:-disabled}"', '{"' + KEY.lower() + '": "${DB_VALUE:-disabled}"}',
            "PASSWORD=${DB_PASSWORD:?must be set}", "PASSWORD=${OTHER:-}",
            "password: ${OTHER:- }", KEY + "=${OTHER:-${FALLBACK:-disabled}}", KEY + "=${A:-${B:-${C:-disabled}}}",
            "password: !!str disabled", "password: !!null",
            "password: !!str <your key>", "password: !!str <service password>", "password: !!str ${DB_PASS}",
            "password: disabled in Python3.12", "password: disabled in PostgreSQL16", "password: disabled in python3.12-slim",
            "password: disabled in PostgreSQL 16", "password: disabled in python:3.12-slim", "token: rotated after node20 upgrade",
            "password: disabled in OpenJDK17u", "password: disabled for 2FA-enabled accounts",
            "password: disabled in build " + "3f9a" * 10, "password: disabled in commit 3f9a0c1e",
            "password: disabled with utf8mb4_bin collation", "password: hashed with argon2id or secp256k1 keys",
            "password: disabled for Win32API clients", "password: encoded with Base64URL",
            "password: disabled for OAuth2PKCE clients", "password: signed with SHA256WithRSA",
            "password: disabled in commit [" + "3f9a0c1e" * 5 + "]", "password: disabled in commit **" + "3f9a0c1e" * 5 + "**",
            "password: disabled in commit [" + "3f9a0c1e" * 5 + "](../commit/" + "3f9a0c1e" * 5 + ")",
            "password: don't log 2fa codes, it's risky", 'Reproduced "password: required/optional", "password: set/unset" refused',
            '"password: true/false", "token: x"', '"password: ${PASSWORD:-disabled}", "password: #TODO set in CI" and', "password: it's \"kept\" in the vault",
            "password: !vault |\n  $ANSIBLE_VAULT;1.1;AES256\n  6638643965383265353834",
        ]
        for text in ordinary:
            with self.subTest(text=text):
                self.assertEqual(scan("note text", text), [])

    def test_long_lines_scan_in_linear_time(self):
        texts = ["a" * 65536, ("password" * 9000)[:65536], ("token= " * 9500)[:65536], chars(ALNUM, 65536),
                 ("x_" * 33000)[:65536], ("a.b." * 17000)[:65536], ("sk-" * 22000)[:65536], ("a_pass_" * 9400)[:65536],
                 ("a-" * 33000)[:65536], ("a=" * 33000)[:65536], ("token=" * 11000)[:65536], ("p:" * 33000)[:65536],
                 ("password: " * 6600)[:65536], ("token: a " * 7300)[:65536], ('"pass": "' * 7300)[:65536],
                 ('"pass": a, ' * 6000)[:65536], ("token: abc a1b2c3d4 " * 3300)[:65536],
                 ("a://b:" * 11000)[:65536], ('"pass":"' * 8200)[:65536], ("${pass:-" * 8200)[:65536], ("PASSWORD=${a:-" * 4600)[:65536], ("PASSWORD=${a:-b}" * 4000)[:65536],
                 ("password: !a " * 5100)[:65536], ("password: # " * 5500)[:65536], ("password: " + "&a " * 20000)[:65536], ("password: " + "&" * 65000)]
        for text in texts:
            with self.subTest(text=text[:24]):
                quarter = whole = float("inf")
                for _ in range(8):
                    quarter = min(quarter, seconds_to_scan(text[:len(text) // 4]))
                    whole = min(whole, seconds_to_scan(text))
                    if whole < 7 * quarter:
                        break
                # Four times the text takes 4 times as long when linear and 16 times when quadratic.
                self.assertLess(whole, 7 * quarter)
                self.assertLess(whole, 2)


if __name__ == "__main__":
    unittest.main()
