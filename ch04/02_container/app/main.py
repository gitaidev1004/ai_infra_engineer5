"""실습용 — 지금 어떤 권한으로 도는지 확인한다."""
import getpass, os
from pathlib import Path


def can_write(path: str) -> bool:
    """그 경로에 파일을 만들 수 있는지 실제로 해 본다."""
    probe = Path(path) / ".write_test"
    try:
        probe.write_text("x", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:          # 권한이 없으면 여기로 온다
        return False


if __name__ == "__main__":
    print(f"user  : {getpass.getuser()}")
    print(f"uid   : {os.getuid()}")      # 0 이면 루트
    for target in ("/etc", "/tmp", "/app"):
        mark = "쓰기 가능" if can_write(target) else "쓰기 불가"
        print(f"{target:<6}: {mark}")
