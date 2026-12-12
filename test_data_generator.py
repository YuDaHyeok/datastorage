import random
from pathlib import Path
from faker import Faker

# 1. 재현 가능하도록 시드(seed) 고정 — 실행할 때마다 똑같은 결과가 나옴
Faker.seed(42)
random.seed(42)
fake = Faker("ko_KR")

# 생성된 SQL 문장들을 순서대로 담아둘 리스트
sql_lines = [
    "USE crowdfunding;",
    "",
]

"""파이썬 값을 SQL 리터럴 문자열로 반환"""
def sql_val(v):
    if v is None:
        return "NULL"
    if isinstance(v, int):
        return str(v)
    escaped = str(v).replace("'", "''") 
    return f"'{escaped}'"


def add_insert(table, values):
    """INSERT INTO 테이블 VALUES (...); 문장을 리스트에 추가"""
    cols = ", ".join(sql_val(v) for v in values)
    sql_lines.append(f"INSERT INTO {table} VALUES ({cols});")


def add_section(title):
    """SQL 파일 안에 단계별 구분 주석 추가"""
    sql_lines.append("")
    sql_lines.append(f"-- ========================================")
    sql_lines.append(f"-- {title}")
    sql_lines.append(f"-- ========================================")


# ============================================================
# 회원, 관리자, 카테고리, 요금제
# ============================================================
add_section("회원, 관리자, 카테고리, 요금제")

# 회원 12명 (1~11번 정상, 12번 탈퇴)
members = {}
for m_id in range(1, 13):
    name = fake.name()
    email = f"user{m_id}@example.com"
    pw = f"pw{m_id:04d}!"
    nickname = f"{fake.word()}{m_id}"[:20]
    phone = fake.phone_number()
    join_date = f"2026-0{((m_id - 1) % 6) + 1}-{((m_id * 2) % 25) + 1:02d}"
    status = "탈퇴" if m_id == 12 else "정상"
    members[m_id] = {
        "name": name,
        "phone": phone,
        "postcode": fake.postcode(),
        "addr": fake.address(),
        "detail_addr": f"{random.randint(101, 1505)}호",
    }
    add_insert("회원", [m_id, email, pw, name, nickname, phone, join_date, status])

# 관리자 3명
admin_roles = ["프로젝트 심사", "정산·환불 관리", "고객·신고 관리"]
for a_id, role in enumerate(admin_roles, start=1):
    add_insert("관리자", [a_id, fake.name(), f"admin{a_id}@crowdfund.kr", role])

# 카테고리 5개
categories = [
    (1, "굿즈", "독립 창작자의 핸드메이드·캐릭터 굿즈"),
    (2, "출판", "독립출판 도서, 에세이, 일러스트북"),
    (3, "디자인", "생활 소품 및 데스크테리어 디자인 제품"),
    (4, "테크", "소형 가젯 및 스마트 액세서리"),
    (5, "보드게임", "창작 보드게임 및 TRPG"),
]
for row in categories:
    add_insert("카테고리", row)

# 요금제 3개 (수수료율: 정수 %)
plans = [
    (1, "베이직", 5),
    (2, "프로", 8),
    (3, "프리미엄", 12),
]
plan_rate = {p[0]: p[2] for p in plans}
for row in plans:
    add_insert("요금제", row)


# ============================================================
# 창작자프로필, 결제수단
# ============================================================
add_section("창작자프로필, 결제수단")

banks = ["국민은행", "신한은행", "카카오뱅크", "우리은행"]
creator_names = ["가죽공방 하루", "종이달 출판사", "미니멀 스튜디오", "주사위 연구소"]
for idx, m_id in enumerate([1, 2, 3, 4]):
    account = f"{random.randint(100,999)}-{random.randint(10,99)}-{random.randint(100000,999999)}"
    add_insert("창작자프로필", [
        m_id,
        creator_names[idx],
        f"{creator_names[idx]}의 창작 프로젝트를 소개합니다.",
        banks[idx],
        account,
        members[m_id]["name"],
        f"2026-07-0{idx + 1}",
    ])

# 결제수단 (회원 5~11번 등록 — 회원당 1개)
card_companies = ["신한카드", "삼성카드", "현대카드", "KB국민카드", "카카오뱅크"]
payment_method_by_member = {}
for pm_id, m_id in enumerate(range(5, 12), start=1):
    method_type = "신용카드" if pm_id % 2 == 1 else "체크카드"
    company = card_companies[pm_id % len(card_companies)]
    masked_card = f"****-****-****-{random.randint(1000, 9999)}"
    payment_method_by_member[m_id] = pm_id
    add_insert("결제수단", [pm_id, m_id, method_type, company, masked_card])


# ============================================================
# 프로젝트 (성공 2개, 무산 1개, 진행중 1개)
# ============================================================
add_section("프로젝트")

projects = [
    # (프로젝트번호, 창작자번호, 카테고리번호, 요금제번호, 제목, 요약, 소개, 대표이미지, 목표금액, 시작일, 종료일, 진행상태, 등록일시)
    (1, 1, 1, 1, "손바느질 천연 가죽 카드지갑 & 키링",
     "오래 쓸수록 멋이 드는 수제 가죽 소품",
     "이탈리아 베지터블 가죽으로 한 땀씩 제작하는 카드지갑과 키링 프로젝트입니다.",
     "https://img.example.com/p1.jpg", 300000, "2026-08-01", "2026-08-31", "성공", "2026-07-20 10:00:00"),
    (2, 2, 2, 2, "새벽 공기를 닮은 독립출판 에세이집",
     "대학생 창작자의 첫 번째 산문집",
     "스무 살의 기록을 담은 200쪽 분량의 독립출판 에세이집과 금속 책갈피입니다.",
     "https://img.example.com/p2.jpg", 200000, "2026-09-01", "2026-09-30", "성공", "2026-08-20 14:30:00"),
    (3, 4, 5, 1, "전략 보드게임: 별빛 항해단",
     "2~4인용 우주 교역 전략 보드게임",
     "행성 간 자원을 교역하며 항로를 개척하는 전략 보드게임 본판입니다.",
     "https://img.example.com/p3.jpg", 1000000, "2026-09-10", "2026-10-10", "무산", "2026-09-01 09:00:00"),
    (4, 3, 3, 3, "미니멀 펠트 데스크 매트",
     "책상 위를 깔끔하게 정리하는 울 펠트 매트",
     "키보드와 마우스를 안정적으로 받쳐주는 친환경 울 펠트 데스크 매트입니다.",
     "https://img.example.com/p4.jpg", 500000, "2026-11-15", "2026-12-25", "진행중", "2026-11-01 11:00:00"),
]
project_plan = {p[0]: p[3] for p in projects}
for row in projects:
    add_insert("프로젝트", row)


# ============================================================
# 프로젝트심사, 비용, 관심프로젝트, 리워드, 후원 (정산은 모금액 계산 후 아래에서 추가)
# ============================================================
add_section("프로젝트심사, 비용, 관심프로젝트, 리워드")

# 프로젝트심사 (프로젝트 4는 반려 후 재심사 승인 이력 포함)
reviews = [
    (1, 1, 1, "2026-07-21 09:00:00", "2026-07-22 15:00:00", "승인", None),
    (2, 2, 1, "2026-08-21 10:00:00", "2026-08-22 11:30:00", "승인", None),
    (3, 3, 1, "2026-09-02 13:00:00", "2026-09-03 16:00:00", "승인", None),
    (4, 4, 1, "2026-11-02 10:00:00", "2026-11-03 14:00:00", "반려", "대표이미지 해상도 부족 및 제작 일정 보완 필요"),
    (5, 4, 1, "2026-11-05 09:30:00", "2026-11-06 16:20:00", "승인", None),
]
for row in reviews:
    add_insert("프로젝트심사", row)

# 비용 (성공 프로젝트 1, 2의 플랫폼 밖 지출 비용)
expenses = [
    (1, 1, "포장", 25000, "2026-09-05"),
    (2, 1, "배송", 18000, "2026-09-12"),
    (3, 1, "광고", 40000, "2026-08-10"),
    (4, 2, "포장", 15000, "2026-10-05"),
    (5, 2, "광고", 30000, "2026-09-10"),
]
for row in expenses:
    add_insert("비용", row)

# 관심프로젝트 (찜)
bookmarks = [
    (5, 1, "2026-08-02 12:00:00"),
    (6, 1, "2026-08-03 18:30:00"),
    (7, 4, "2026-11-16 09:15:00"),
    (8, 4, "2026-11-18 21:00:00"),
    (9, 4, "2026-11-20 14:40:00"),
    (10, 2, "2026-09-03 11:20:00"),
]
for row in bookmarks:
    add_insert("관심프로젝트", row)

# 리워드
rewards = [
    # (리워드번호, 프로젝트번호, 리워드명, 설명, 후원금액, 제작단가, 제한수량, 배송여부, 예상전달일, 판매상태)
    (101, 1, "천연 가죽 카드지갑", "카드 4장 수납 가능한 수제 지갑", 50000, 20000, 50, "Y", "2026-09-15", "판매중"),
    (102, 1, "가죽 키링", "이니셜 각인 가능 가죽 키링", 20000, 7000, 100, "Y", "2026-09-25", "판매중"),
    (103, 1, "감사 디지털 월페이퍼", "이메일로 발송되는 고화질 배경화면", 10000, None, None, "N", None, "판매중"),
    (201, 2, "독립출판 에세이집 단권", "200쪽 무선제본 단행본", 25000, 10000, 100, "Y", "2026-10-20", "판매중"),
    (202, 2, "에세이집 + 금속 책갈피 세트", "단행본 1권과 전용 금속 책갈피", 35000, 14000, 50, "Y", "2026-10-20", "판매중"),
    (301, 3, "별빛 항해단 보드게임 본판", "기본판 구성품 전체", 45000, 22000, 100, "Y", "2026-11-30", "판매중"),
    (401, 4, "미니멀 펠트 데스크 매트", "800x400mm 울 펠트 매트", 32000, 12000, 80, "Y", "2027-01-15", "판매중"),
]
reward_price = {r[0]: r[4] for r in rewards}
for row in rewards:
    add_insert("리워드", row)


# ============================================================
# 리워드옵션
# ============================================================
add_section("리워드옵션")

options = [
    (1001, 101, "색상", "블랙"),
    (1002, 101, "색상", "브라운"),
    (1003, 102, "색상", "네이비"),
    (1004, 102, "색상", "버건디"),
    (2002, 202, "책갈피색상", "그린"),
    (2003, 202, "책갈피색상", "베이지"),
    (4001, 401, "색상", "다크그레이"),
    (4002, 401, "색상", "크림"),
]
for row in options:
    add_insert("리워드옵션", row)


# ============================================================
# [통합 계산]후원, 결제, 후원상세, 환불, 정산, 후기, 배송, 배송품목
# 금액과 상태가 100% 일치하도록 자동 계산
# ============================================================

# 상황 정의:
# (후원번호, 회원번호, 프로젝트번호, 후원일시, 추가후원금, 승인여부, 후원상태, 품목리스트[(리워드번호, 옵션번호, 수량)])
pledge_scenarios = [
    # 프로젝트 1 (성공)
    (1, 5, 1, "2026-08-05 14:10:00", 5000,  "Y", "후원완료", [(101, 1001, 2), (102, 1003, 1)]),  # 분할배송 + 후기
    (2, 6, 1, "2026-08-08 19:20:00", 0,     "Y", "후원완료", [(101, 1002, 3)]),                   # 일반배송 + 후기
    (3, 7, 1, "2026-08-12 11:05:00", 0,     "Y", "후원완료", [(102, 1004, 2), (103, None, 1)]),   # 배송O + 배송N 혼합 + 후기
    (4, 8, 1, "2026-08-15 22:30:00", 30000, "Y", "후원완료", []),                                 # 선물 없이 후원
    (5, 9, 1, "2026-08-20 16:45:00", 0,     "N", "결제실패", [(101, 1001, 1)]),                   # 결제 실패 케이스!
    # 프로젝트 2 (성공)
    (6, 5, 2, "2026-09-05 10:00:00", 0,     "Y", "후원완료", [(201, None, 4)]),
    (7, 10, 2, "2026-09-12 15:40:00", 10000, "Y", "후원완료", [(202, 2002, 4)]),
    # 프로젝트 3 (무산 -> 승인 'Y' 전원 전액 환불)
    (8, 6, 3, "2026-09-15 13:20:00", 0,     "Y", "환불",     [(301, None, 2)]),
    (9, 11, 3, "2026-09-20 17:10:00", 5000, "Y", "환불",     [(301, None, 1)]),
    # 프로젝트 4 (진행중)
    (10, 7, 4, "2026-11-20 20:00:00", 0,    "Y", "후원완료", [(401, 4001, 2)]),
]

add_section("후원")
payment_rows = []
detail_rows = []
refund_rows = []
project_raised = {1: 0, 2: 0, 3: 0, 4: 0}

detail_id = 1
refund_id = 1
detail_id_map = {}  # (후원번호, 리워드번호) -> 후원상세번호 기록 (배송품목 연결용)

for p_id, m_id, proj_id, p_time, extra, approved, p_status, items in pledge_scenarios:
    # 배송이 필요한 후원만 배송지 입력 (선물 없이 후원은 배송지 NULL)
    if items:
        m = members[m_id]
        recv, phone, post, addr, d_addr, memo = (
            m["name"], m["phone"], m["postcode"], m["addr"], m["detail_addr"], "문 앞에 놓아주세요"
        )
    else:
        recv = phone = post = addr = d_addr = memo = None

    add_insert("후원", [p_id, m_id, proj_id, p_time, extra, p_status, recv, phone, post, addr, d_addr, memo])

    # 후원상세 및 결제금액 계산: (후원당시금액 * 수량의 합) + 추가후원금
    items_total = 0
    for r_id, opt_id, qty in items:
        unit_price = reward_price[r_id]
        items_total += unit_price * qty
        detail_rows.append((detail_id, p_id, r_id, opt_id, qty, unit_price))
        detail_id_map[(p_id, r_id)] = detail_id
        detail_id += 1

    pay_amount = items_total + extra
    pm_id = payment_method_by_member[m_id]
    payment_rows.append((p_id, p_id, pm_id, pay_amount, p_time, approved))

    # 승인여부가 'Y'인 건만 프로젝트 모금액에 합산
    if approved == "Y":
        project_raised[proj_id] += pay_amount

    # 프로젝트 3(무산)의 승인된 결제는 전액 환불
    if proj_id == 3 and approved == "Y":
        refund_rows.append((refund_id, p_id, pay_amount, "2026-10-12 10:00:00"))
        refund_id += 1

# 정산 (성공 프로젝트 1, 2만 생성 — 수수료와 지급금액 자동 계산)
add_section("정산 (성공 프로젝트만)")
settlement_meta = [
    (1, 1, "완료", "2026-09-07", "2026-09-07"),
    (2, 2, "예정", "2026-10-15", None),
]
for s_id, proj_id, s_status, due_date, paid_date in settlement_meta:
    raised = project_raised[proj_id]
    rate = plan_rate[project_plan[proj_id]]
    fee = raised * rate // 100
    payout = raised - fee
    add_insert("정산", [s_id, proj_id, raised, rate, fee, payout, s_status, due_date, paid_date])

# 결제, 후기, 배송
add_section("결제, 후기, 배송")
for row in payment_rows:
    add_insert("결제", row)

# 후기 (성공 프로젝트 1의 정상 후원 1, 2, 3번만 작성)
reviews_user = [
    (1, 1, 5, "가죽 질감이 정말 좋고 바느질이 튼튼합니다! 분할 배송 안내도 친절했어요.", "2026-09-28 18:00:00", None),
    (2, 2, 4, "색상이 사진보다 살짝 어둡지만 고급스럽습니다.", "2026-09-20 12:15:00", "2026-09-21 09:00:00"),
    (3, 3, 5, "키링 각인이 깔끔하게 나왔고 월페이퍼도 마음에 들어요.", "2026-09-27 21:30:00", None),
]
for row in reviews_user:
    add_insert("후기", row)

# 배송 (성공 프로젝트의 배송 필요 후원만 — 후원 1번은 분할 배송 2건!)
shipments = [
    (1, 1, "CJ대한통운", f"6400{random.randint(10000000, 99999999)}", "2026-09-14", "완료"),   # 후원1 1차 발송 (지갑)
    (2, 1, "CJ대한통운", f"6400{random.randint(10000000, 99999999)}", "2026-09-24", "배송중"), # 후원1 2차 발송 (키링)
    (3, 2, "우체국택배", f"6890{random.randint(10000000, 99999999)}", "2026-09-14", "완료"),
    (4, 3, "로젠택배",   f"9100{random.randint(10000000, 99999999)}", "2026-09-24", "완료"),
    (5, 6, None,         None,                                        None,         "준비"),   # 발송 전이므로 NULL
    (6, 7, "한진택배",   f"4100{random.randint(10000000, 99999999)}", "2026-10-19", "배송중"),
]
for row in shipments:
    add_insert("배송", row)

# 후원상세, 환불
add_section("후원상세, 환불")
for row in detail_rows:
    add_insert("후원상세", row)
for row in refund_rows:
    add_insert("환불", row)

# 배송품목
add_section("배송품목")
shipment_items = [
    (1, detail_id_map[(1, 101)], 2),  # 배송 1: 후원1의 카드지갑 2개
    (2, detail_id_map[(1, 102)], 1),  # 배송 2: 후원1의 키링 1개 (분할 배송!)
    (3, detail_id_map[(2, 101)], 3),  # 배송 3: 후원2의 카드지갑 3개
    (4, detail_id_map[(3, 102)], 2),  # 배송 4: 후원3의 키링 2개 (월페이퍼는 배송여부 'N'이라 제외)
    (5, detail_id_map[(6, 201)], 4),  # 배송 5: 후원6의 에세이집 4개
    (6, detail_id_map[(7, 202)], 4),  # 배송 6: 후원7의 에세이집+책갈피 4개
]
for row in shipment_items:
    add_insert("배송품목", row)


# ============================================================
# 최종 SQL 파일 저장
# ============================================================
output_path = Path(__file__).parent / "02_data.sql"
output_path.write_text("\n".join(sql_lines) + "\n", encoding="utf-8")
print(f"생성 완료: {output_path} (총 {len(sql_lines)}줄)")
