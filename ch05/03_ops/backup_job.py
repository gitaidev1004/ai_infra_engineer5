"""백업 수행과 보관 주기 관리 — 3-2-1 규칙을 코드로 지킨다."""
import hashlib, json, shutil, tarfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
BASE = Path(__file__).resolve().parent
SRC_DIRS = [BASE / "data", BASE / "config"]   # 백업할 원본 폴더
BACKUP_DIR = BASE / "backups"                 # 1차 보관소 (블록 스토리지)
VAULT_DIR = BASE / "vault"                    # 2차 보관소 (다른 매체 가정)
KEEP_DAYS = 14                                # 보관 기간

def 지금():
    return datetime.now(KST)

def 체크섬(path):   # 파일이 깨지지 않았는지 확인할 지문을 만든다
    h = hashlib.sha256()
    with path.open("rb") as f:
        for 조각 in iter(lambda: f.read(1024 * 1024), b""):
            h.update(조각)
    return h.hexdigest()

def 백업_만들기():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    대상 = BACKUP_DIR / ("backup-%s.tar.gz" % 지금().strftime("%Y%m%d-%H%M"))
    with tarfile.open(대상, "w:gz") as tar:
        for d in SRC_DIRS:
            if d.exists():
                tar.add(d, arcname=d.name)      # 긴 경로 대신 폴더 이름만
    return 대상

def 사본_옮기기(원본):   # 두 번째 매체에 한 벌 더 둔다
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    사본 = VAULT_DIR / 원본.name
    shutil.copy2(원본, 사본)
    return 사본

def 오래된것_지우기():   # 지우지 않으면 디스크가 먼저 찬다
    한계 = 지금() - timedelta(days=KEEP_DAYS)
    지운것 = []
    for d in (BACKUP_DIR, VAULT_DIR):
        for f in sorted(d.glob("backup-*.tar.gz")):
            if datetime.fromtimestamp(f.stat().st_mtime, KST) < 한계:
                f.unlink()
                지운것.append(f.name)
    return 지운것

def 칸(글자, 폭):   # 한글은 두 칸 폭이다
    쓴폭 = sum(2 if ord(ch) > 0x2000 else 1 for ch in 글자)
    return 글자 + " " * max(0, 폭 - 쓴폭)

def 실행():
    시작 = 지금()
    원본 = 백업_만들기()
    사본 = 사본_옮기기(원본)
    같음 = 체크섬(원본) == 체크섬(사본)
    지운것 = 오래된것_지우기()

    결과 = {"시각": 시작.isoformat(timespec="seconds"), "파일": 원본.name,
            "크기_바이트": 원본.stat().st_size, "사본_위치": 사본.parent.name,
            "무결성": "일치" if 같음 else "불일치", "삭제_건수": len(지운것),
            "소요_초": round((지금() - 시작).total_seconds(), 2)}
    with (BACKUP_DIR / "backup_log.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(결과, ensure_ascii=False) + "\n")

    for 이름 in 결과:
        print(칸(이름, 14) + ": " + str(결과[이름]))
    return 0 if 같음 else 1

if __name__ == "__main__":
    raise SystemExit(실행())
