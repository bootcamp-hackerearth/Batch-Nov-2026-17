from argparse import ArgumentParser
from getpass import getpass
from pathlib import Path
import secrets
from urllib.parse import quote

parser = ArgumentParser()
parser.add_argument(
    "--with-tests", action="store_true", help="add the two dedicated MySQL test URLs"
)
args = parser.parse_args()
path = Path(__file__).resolve().parents[1] / ".env"
if path.exists() and not args.with_tests:
    raise SystemExit(".env already exists; not overwritten. Edit it locally if needed.")
if args.with_tests and not path.exists():
    raise SystemExit("Create the normal .env first.")
username = input("MySQL project user [cm]: ").strip() or "cm"
password = getpass("MySQL password (hidden): ")
if not password:
    raise SystemExit("Password cannot be empty")
prefix = (
    f"mysql+pymysql://{quote(username, safe='')}:"
    f"{quote(password, safe='')}@localhost:3306/"
)
if args.with_tests:
    existing = path.read_text()
    if any(
        line.startswith(("MYSQL_UNIT_TEST_DATABASE_URL=", "MYSQL_TEST_DATABASE_URL="))
        for line in existing.splitlines()
    ):
        raise SystemExit("Test URLs already present. Edit .env locally if needed.")
    with path.open("a") as handle:
        handle.write(
            "\nMYSQL_UNIT_TEST_DATABASE_URL=" + prefix + "condition_db_unit_test\n"
        )
        handle.write("MYSQL_TEST_DATABASE_URL=" + prefix + "condition_db_test\n")
else:
    template = (path.parent / ".env.example").read_text()
    lines = []
    for line in template.splitlines():
        if line.startswith("DATABASE_URL="):
            line = "DATABASE_URL=" + prefix + "condition_db"
        elif line.startswith("SECRET_KEY="):
            line = "SECRET_KEY=" + secrets.token_hex(32)
        lines.append(line)
    path.write_text("\n".join(lines) + "\n")
print("Local .env updated; contents were not printed. Do not commit it.")
