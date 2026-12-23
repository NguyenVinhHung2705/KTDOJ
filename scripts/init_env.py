from pathlib import Path
from secrets import token_urlsafe

root = Path(__file__).resolve().parents[1]
template = (root / ".env.example").read_text(encoding="utf-8")
values = []
for line in template.splitlines():
    if line in {"DJANGO_SECRET_KEY=", "POSTGRES_PASSWORD="}:
        line += token_urlsafe(48)
    values.append(line)

try:
    with (root / ".env").open("x", encoding="utf-8") as output:
        output.write("\n".join(values) + "\n")
except FileExistsError:
    print("Existing .env kept unchanged.")
