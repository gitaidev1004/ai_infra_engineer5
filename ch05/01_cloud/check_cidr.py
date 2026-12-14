"""IP 대역(CIDR)이 서로 겹치는지 검사한다. 하이브리드 설계의 첫 점검이다."""
import ipaddress

# 설계서에 적은 대역 목록: (이름, 대역)
대역표 = [("사내 전산실", "10.10.0.0/16"), ("클라우드 운영", "10.20.0.0/16"),
          ("클라우드 개발", "10.30.0.0/16"), ("예약 대역", "10.40.0.0/16"),
          ("연결 구간", "172.16.0.0/24"),
          ("잘못된 예", "10.20.5.0/24")]   # 운영 대역 안에 들어가 있다

def 검사(표):   # 두 개씩 짝지어 겹치는지 본다
    망들 = [(이름, ipaddress.ip_network(주소)) for 이름, 주소 in 표]
    충돌 = []
    for i in range(len(망들)):
        for j in range(i + 1, len(망들)):
            a이름, a망 = 망들[i]
            b이름, b망 = 망들[j]
            if a망.overlaps(b망):
                충돌.append((a이름, str(a망), b이름, str(b망)))
    return 망들, 충돌

if __name__ == "__main__":
    망들, 충돌 = 검사(대역표)
    print("[대역 목록]")
    for 이름, 망 in 망들:
        print("  %-14s %-18s 주소 %s개"
              % (이름, str(망), format(망.num_addresses, ",")))
    print()
    if 충돌:
        print("[겹침 발견] %d건 — 설계를 고쳐야 한다" % len(충돌))
        for a, an, c, cn in 충돌:
            print("  %s(%s) 와 %s(%s) 가 겹친다" % (a, an, c, cn))
    else:
        print("[정상] 겹치는 대역이 없다")
