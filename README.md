# 폴리마켓 아비트라지 봇 (Polymarket Arbitrage Bot)

폴리마켓에서 Yes/No 티켓 가격 합이 1.0 미만일 때 아비트라지 기회를 자동으로 포착하고 실행하는 봇입니다.

## 🎯 주요 기능

- **실시간 가격 모니터링**: 여러 시장의 Yes/No 티켓 가격을 실시간으로 추적
- **아비트라지 기회 감지**: `yes_price + no_price < 0.99` 조건을 만족하는 순간 자동 감지
- **데이터 로깅**: CSV 및 SQLite DB에 가격 데이터 저장 (아비트라지 기회 분석용)
- **자동 거래 실행**: Web3를 통한 자동 주문 실행 (선택사항)

## 📋 사전 요구사항

- Python 3.8 이상
- 폴리마켓 계정 및 지갑 (실제 거래 시)
- Polygon 네트워크 RPC 접근

## 🚀 설치 방법

1. **저장소 클론 또는 다운로드**

```bash
cd polymarket_arbitrage_bot
```

2. **가상환경 생성 및 활성화** (권장)

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **필수 패키지 설치**

```bash
pip install -r requirements.txt
```

4. **환경 변수 설정**

```bash
cp .env.example .env
# .env 파일을 열어 실제 값으로 수정
```

## ⚙️ 설정

`.env` 파일에서 다음 설정을 조정할 수 있습니다:

- `MIN_PROFIT_MARGIN`: 최소 수익률 (기본값: 0.01 = 1%)
- `SCAN_INTERVAL`: 시장 스캔 간격 (초)
- `MAX_MARKETS_TO_MONITOR`: 동시 모니터링할 시장 수
- `PRIVATE_KEY`: 지갑 프라이빗 키 (실제 거래 시 필요)
- `ENABLE_DATA_LOGGING`: 데이터 로깅 활성화 여부

## 📖 사용 방법

### 1. 데이터 로깅 모드 (거래 없이 가격만 기록)

```bash
# .env에서 PRIVATE_KEY를 비워두면 데이터 로깅만 수행
python bot.py
```

이 모드에서는:
- 활성 시장의 가격을 주기적으로 조회
- CSV 및 SQLite DB에 가격 데이터 저장
- 아비트라지 기회 발견 시 콘솔에 출력 (거래는 실행하지 않음)

### 2. 실제 거래 모드

```bash
# .env에 PRIVATE_KEY를 설정한 후 실행
python bot.py
```

**⚠️ 주의**: 실제 거래 모드는 실제 자금을 사용합니다. 충분한 테스트 후 사용하세요.

### 3. 특정 시장만 모니터링

`bot.py` 파일을 수정하여 특정 시장 ID만 모니터링할 수 있습니다:

```python
bot = PolyArbitrageBot(market_ids=["market-id-1", "market-id-2"])
bot.run()
```

## 📊 데이터 분석

### 분석 스크립트 사용

```bash
# 최근 24시간 데이터 분석
python3 analyze_data.py

# 최근 1시간 데이터 분석
python3 analyze_data.py 1

# 분석 + CSV 내보내기
python3 analyze_data.py 24 --export
```

자세한 터미널 명령어는 [COMMANDS.md](COMMANDS.md)를 참고하세요.

### CSV 파일 분석

로그 데이터는 `./logs/price_data.csv`에 저장됩니다. 다음 정보가 포함됩니다:

- `timestamp`: 기록 시간
- `market_id`: 시장 ID
- `yes_price`, `no_price`: Yes/No 티켓 가격
- `total_cost`: 가격 합계
- `arbitrage_opportunity`: 아비트라지 기회 여부 (1/0)
- `potential_profit`: 예상 수익률

### SQLite DB 쿼리 예시

```python
import sqlite3

conn = sqlite3.connect('./logs/price_data.db')
cursor = conn.cursor()

# 최근 24시간 아비트라지 기회 조회
cursor.execute('''
    SELECT market_id, timestamp, potential_profit 
    FROM price_data 
    WHERE arbitrage_opportunity = 1 
    AND timestamp >= datetime('now', '-24 hours')
    ORDER BY potential_profit DESC
''')

for row in cursor.fetchall():
    print(row)
```

### 통계 조회

봇 실행 중 통계가 주기적으로 출력됩니다. 또는 `data_logger.py`의 `get_arbitrage_statistics()` 메서드를 직접 호출할 수 있습니다.

## 🔧 코드 구조

```
polymarket_arbitrage_bot/
├── bot.py              # 메인 봇 코드
├── analyze_data.py     # 데이터 분석 스크립트
├── data_logger.py      # 데이터 로깅 모듈
├── config.py           # 설정 파일
├── test_bot.py         # 테스트 스크립트
├── requirements.txt    # 필수 패키지 목록
├── .env.example        # 환경 변수 예시
├── .gitignore          # Git 제외 파일 목록
├── README.md           # 이 파일
├── COMMANDS.md         # 터미널 명령어 가이드
└── logs/               # 로그 파일 저장 디렉토리 (Git 제외)
    ├── price_data.csv
    └── price_data.db
```

## 🚨 주의사항

1. **API 레이트 리미트**: 폴리마켓 API는 요청 제한이 있습니다. `SCAN_INTERVAL`을 적절히 설정하세요.
2. **가스비**: Polygon 네트워크는 가스비가 저렴하지만, 작은 수익을 노릴 때는 가스비가 수익을 갉아먹을 수 있습니다.
3. **슬리피지**: 실제 거래 시 가격 변동으로 인한 슬리피지가 발생할 수 있습니다.
4. **동시성**: 아비트라지는 "동시성"이 중요합니다. Yes 티켓을 샀는데 그 사이 No 티켓 가격이 올라가면 손실이 발생할 수 있습니다.

## 🔮 향후 개선 사항

- [ ] WebSocket을 통한 실시간 가격 업데이트
- [ ] `asyncio`를 활용한 병렬 시장 모니터링
- [ ] Atomic Arbitrage 구현 (스마트 컨트랙트를 통한 원자적 거래)
- [ ] `py-clob-client` SDK 통합
- [ ] 백테스팅 기능 추가
- [ ] 알림 기능 (텔레그램, 이메일 등)

## 📚 참고 자료

- [Polymarket API 문서](https://docs.polymarket.com)
- [CLOB API 문서](https://docs.polymarket.com/developers/CLOB)
- [py-clob-client GitHub](https://github.com/Polymarket/py-clob-client)

## ⚖️ 면책 조항

이 봇은 교육 및 연구 목적으로 제공됩니다. 실제 거래에 사용할 경우 발생하는 모든 손실에 대해 개발자는 책임을 지지 않습니다. 충분한 테스트와 검증 후 사용하시기 바랍니다.

## 📝 라이선스

이 프로젝트는 교육 목적으로 자유롭게 사용할 수 있습니다.
