"""Create the first KTDOJ administrator, without logging a password."""
import secrets
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
credentials = root / ".env.admin"
if credentials.exists():
    raise SystemExit("Da co .env.admin. Khong ghi de thong tin dang nhap.")

password = secrets.token_urlsafe(24)
with credentials.open("x", encoding="utf-8") as f:
    f.write(f"KTDOJ_ADMIN=ktadmin\nKTDOJ_PASSWORD={password}\n")
try:
    subprocess.run(
        ["docker", "compose", "exec", "-T", "backend", "python", "manage.py", "init_admin"],
        cwd=root, input=password + "\n", text=True, check=True,
    )
except (OSError, subprocess.CalledProcessError):
    credentials.unlink()
    raise
print("Da luu thong tin dang nhap cuc bo trong .env.admin")
