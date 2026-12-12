DROP DATABASE IF EXISTS crowdfunding;

CREATE DATABASE crowdfunding;

USE crowdfunding;

/* 기본틀
하나하나 적기 귀찮으니 복붙해서 쓰는용

CREATE TABLE 테이블이름 (

PRIMARY KEY (),
UNIQUE (),
CHECK (),
FOREIGN KEY () REFERENCES () ON DELETE
);

*/

CREATE TABLE 회원 (
    회원번호 INT NOT NULL,
    이메일 VARCHAR(100) NOT NULL,
    비밀번호 VARCHAR(50) NOT NULL,
    이름 VARCHAR(20) NOT NULL,
    닉네임 VARCHAR(20) NOT NULL,
    연락처 VARCHAR(20) NOT NULL,
    가입일자 DATE NOT NULL,
    회원상태 VARCHAR(10) NOT NULL DEFAULT '정상',
    PRIMARY KEY (회원번호),
    UNIQUE (이메일),
    CHECK (회원상태 IN ('정상', '탈퇴'))
);

CREATE TABLE 관리자 (
    관리자번호 INT NOT NULL,
    이름 VARCHAR(20) NOT NULL,
    이메일 VARCHAR(100) NOT NULL,
    담당업무 VARCHAR(50) NOT NULL,
    PRIMARY KEY (관리자번호),
    UNIQUE (이메일)
);

CREATE TABLE 카테고리 (
    카테고리번호 INT NOT NULL,
    카테고리명 VARCHAR(30) NOT NULL,
    설명 VARCHAR(200),
    PRIMARY KEY (카테고리번호),
    UNIQUE (카테고리명)
);

CREATE TABLE 요금제 (
    요금제번호 INT NOT NULL,
    요금제명 VARCHAR(30) NOT NULL,
    수수료율 INT NOT NULL,
    PRIMARY KEY (요금제번호),
    UNIQUE (요금제명),
    CHECK (
        수수료율 >= 0
        AND 수수료율 <= 100
    )
);

CREATE TABLE 창작자프로필 (
    회원번호 INT NOT NULL,
    창작자명 VARCHAR(50) NOT NULL,
    소개 TEXT,
    정산은행 VARCHAR(20),
    정산계좌번호 VARCHAR(30),
    예금주 VARCHAR(20),
    등록일자 DATE NOT NULL,
    PRIMARY KEY (회원번호),
    FOREIGN KEY (회원번호) REFERENCES 회원 (회원번호) ON DELETE CASCADE
);

CREATE TABLE 결제수단 (
    결제수단번호 INT NOT NULL,
    회원번호 INT NOT NULL,
    수단종류 VARCHAR(10) NOT NULL,
    카드사 VARCHAR(20) NOT NULL,
    카드번호 VARCHAR(20) NOT NULL,
    PRIMARY KEY (결제수단번호),
    UNIQUE (회원번호),
    CHECK (수단종류 IN ('신용카드', '체크카드')),
    FOREIGN KEY (회원번호) REFERENCES 회원 (회원번호) ON DELETE CASCADE
);

CREATE TABLE 프로젝트 (
    프로젝트번호 INT NOT NULL,
    창작자번호 INT NOT NULL,
    카테고리번호 INT NOT NULL,
    요금제번호 INT NOT NULL,
    제목 VARCHAR(100) NOT NULL,
    요약 VARCHAR(200),
    소개 TEXT,
    대표이미지 VARCHAR(200),
    목표금액 INT NOT NULL,
    시작일 DATE NOT NULL,
    종료일 DATE NOT NULL,
    진행상태 VARCHAR(10) NOT NULL DEFAULT '심사중',
    등록일시 DATETIME NOT NULL,
    PRIMARY KEY (프로젝트번호),
    CHECK (목표금액 > 0),
    CHECK (종료일 > 시작일),
    CHECK (
        진행상태 IN ('심사중', '진행중', '성공', '무산')
    ),
    FOREIGN KEY (창작자번호) REFERENCES 창작자프로필 (회원번호) ON DELETE NO ACTION,
    FOREIGN KEY (카테고리번호) REFERENCES 카테고리 (카테고리번호) ON DELETE NO ACTION,
    FOREIGN KEY (요금제번호) REFERENCES 요금제 (요금제번호) ON DELETE NO ACTION
);

CREATE TABLE 프로젝트심사 (
    심사번호 INT NOT NULL,
    프로젝트번호 INT NOT NULL,
    관리자번호 INT,
    요청일시 DATETIME NOT NULL,
    심사일시 DATETIME,
    심사결과 VARCHAR(10) NOT NULL DEFAULT '대기',
    반려사유 VARCHAR(200),
    PRIMARY KEY (심사번호),
    CHECK (심사결과 IN ('대기', '승인', '반려')),
    FOREIGN KEY (관리자번호) REFERENCES 관리자 (관리자번호) ON DELETE SET NULL,
    FOREIGN KEY (프로젝트번호) REFERENCES 프로젝트 (프로젝트번호) ON DELETE CASCADE
);

CREATE TABLE 정산 (
    정산번호 INT NOT NULL,
    프로젝트번호 INT NOT NULL,
    모금액 INT NOT NULL,
    적용수수료율 INT NOT NULL,
    수수료 INT NOT NULL,
    지급금액 INT NOT NULL,
    정산상태 VARCHAR(10) NOT NULL DEFAULT '예정',
    지급예정일 DATE NOT NULL,
    지급일 DATE,
    PRIMARY KEY (정산번호),
    UNIQUE (프로젝트번호),
    CHECK (모금액 >= 0),
    CHECK (
        적용수수료율 >= 0
        AND 적용수수료율 <= 100
    ),
    CHECK (수수료 >= 0),
    CHECK (지급금액 >= 0),
    CHECK (정산상태 IN ('예정', '완료')),
    FOREIGN KEY (프로젝트번호) REFERENCES 프로젝트 (프로젝트번호) ON DELETE NO ACTION
);

CREATE TABLE 비용 (
    비용번호 INT NOT NULL,
    프로젝트번호 INT NOT NULL,
    비용유형 VARCHAR(10) NOT NULL,
    금액 INT NOT NULL,
    지출일자 DATE NOT NULL,
    PRIMARY KEY (비용번호),
    CHECK (
        비용유형 IN ('포장', '배송', '광고', '기타')
    ),
    CHECK (금액 >= 0),
    FOREIGN KEY (프로젝트번호) REFERENCES 프로젝트 (프로젝트번호) ON DELETE NO ACTION
);

CREATE TABLE 관심프로젝트 (
    회원번호 INT NOT NULL,
    프로젝트번호 INT NOT NULL,
    등록일시 DATETIME NOT NULL,
    PRIMARY KEY (회원번호, 프로젝트번호),
    FOREIGN KEY (회원번호) REFERENCES 회원 (회원번호) ON DELETE CASCADE,
    FOREIGN KEY (프로젝트번호) REFERENCES 프로젝트 (프로젝트번호) ON DELETE CASCADE
);

CREATE TABLE 리워드 (
    리워드번호 INT NOT NULL,
    프로젝트번호 INT NOT NULL,
    리워드명 VARCHAR(50) NOT NULL,
    설명 VARCHAR(200),
    후원금액 INT NOT NULL,
    제작단가 INT,
    제한수량 INT,
    배송여부 CHAR(1) NOT NULL DEFAULT 'Y',
    예상전달일 DATE,
    판매상태 VARCHAR(10) NOT NULL DEFAULT '판매중',
    PRIMARY KEY (리워드번호),
    CHECK (후원금액 > 0),
    CHECK (제작단가 >= 0),
    CHECK (제한수량 > 0),
    CHECK (배송여부 IN ('Y', 'N')),
    CHECK (판매상태 IN ('판매중', '품절')),
    FOREIGN KEY (프로젝트번호) REFERENCES 프로젝트 (프로젝트번호) ON DELETE CASCADE
);

CREATE TABLE 후원 (
    후원번호 INT NOT NULL,
    회원번호 INT NOT NULL,
    프로젝트번호 INT NOT NULL,
    후원일시 DATETIME NOT NULL,
    추가후원금 INT NOT NULL DEFAULT 0,
    후원상태 VARCHAR(10) NOT NULL DEFAULT '후원완료',
    수령인 VARCHAR(20),
    연락처 VARCHAR(20),
    우편번호 VARCHAR(10),
    주소 VARCHAR(100),
    상세주소 VARCHAR(100),
    배송요청사항 VARCHAR(100),
    PRIMARY KEY (후원번호),
    CHECK (추가후원금 >= 0),
    CHECK (
        후원상태 IN ('후원완료', '환불', '결제실패')
    ),
    FOREIGN KEY (회원번호) REFERENCES 회원 (회원번호) ON DELETE NO ACTION,
    FOREIGN KEY (프로젝트번호) REFERENCES 프로젝트 (프로젝트번호) ON DELETE NO ACTION
);

CREATE TABLE 리워드옵션 (
    옵션번호 INT NOT NULL,
    리워드번호 INT NOT NULL,
    옵션명 VARCHAR(20) NOT NULL,
    옵션값 VARCHAR(20) NOT NULL,
    PRIMARY KEY (옵션번호),
    FOREIGN KEY (리워드번호) REFERENCES 리워드 (리워드번호) ON DELETE CASCADE
);

CREATE TABLE 후기 (
    후기번호 INT NOT NULL,
    후원번호 INT NOT NULL,
    별점 INT NOT NULL,
    내용 TEXT,
    작성일시 DATETIME NOT NULL,
    수정일시 DATETIME,
    PRIMARY KEY (후기번호),
    UNIQUE (후원번호),
    CHECK (
        별점 >= 1
        AND 별점 <= 5
    ),
    FOREIGN KEY (후원번호) REFERENCES 후원 (후원번호) ON DELETE NO ACTION
);

CREATE TABLE 결제 (
    결제번호 INT NOT NULL,
    후원번호 INT NOT NULL,
    결제수단번호 INT NOT NULL,
    결제금액 INT NOT NULL,
    결제일시 DATETIME NOT NULL,
    승인여부 CHAR(1) NOT NULL DEFAULT 'Y',
    PRIMARY KEY (결제번호),
    UNIQUE (후원번호),
    CHECK (결제금액 > 0),
    CHECK (승인여부 IN ('Y', 'N')),
    FOREIGN KEY (후원번호) REFERENCES 후원 (후원번호) ON DELETE NO ACTION,
    FOREIGN KEY (결제수단번호) REFERENCES 결제수단 (결제수단번호) ON DELETE NO ACTION
);

CREATE TABLE 배송 (
    배송번호 INT NOT NULL,
    후원번호 INT NOT NULL,
    택배사 VARCHAR(20),
    송장번호 VARCHAR(30),
    발송일 DATE,
    배송상태 VARCHAR(10) NOT NULL DEFAULT '준비',
    PRIMARY KEY (배송번호),
    CHECK (배송상태 IN ('준비', '배송중', '완료')),
    FOREIGN KEY (후원번호) REFERENCES 후원 (후원번호) ON DELETE NO ACTION
);

CREATE TABLE 후원상세 (
    후원상세번호 INT NOT NULL,
    후원번호 INT NOT NULL,
    리워드번호 INT NOT NULL,
    옵션번호 INT,
    수량 INT NOT NULL DEFAULT 1,
    후원당시금액 INT NOT NULL,
    PRIMARY KEY (후원상세번호),
    CHECK (수량 > 0),
    CHECK (후원당시금액 > 0),
    FOREIGN KEY (후원번호) REFERENCES 후원 (후원번호) ON DELETE NO ACTION,
    FOREIGN KEY (리워드번호) REFERENCES 리워드 (리워드번호) ON DELETE NO ACTION,
    FOREIGN KEY (옵션번호) REFERENCES 리워드옵션 (옵션번호) ON DELETE NO ACTION
);

CREATE TABLE 환불 (
    환불번호 INT NOT NULL,
    결제번호 INT NOT NULL,
    환불금액 INT NOT NULL,
    환불일시 DATETIME NOT NULL,
    PRIMARY KEY (환불번호),
    UNIQUE (결제번호),
    CHECK (환불금액 > 0),
    FOREIGN KEY (결제번호) REFERENCES 결제 (결제번호) ON DELETE NO ACTION
);

CREATE TABLE 배송품목 (
    배송번호 INT NOT NULL,
    후원상세번호 INT NOT NULL,
    수량 INT NOT NULL DEFAULT 1,
    PRIMARY KEY (배송번호, 후원상세번호),
    CHECK (수량 > 0),
    FOREIGN KEY (배송번호) REFERENCES 배송 (배송번호) ON DELETE NO ACTION,
    FOREIGN KEY (후원상세번호) REFERENCES 후원상세 (후원상세번호) ON DELETE NO ACTION
);