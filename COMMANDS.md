# 터미널 명령어 가이드

## 🚀 봇 실행 관련

### 봇 실행
```bash
# 기본 실행 (포그라운드)
python3 bot.py

# 백그라운드 실행
python3 bot.py &

# 백그라운드 실행 후 프로세스 ID 확인
python3 bot.py &
echo $!
```

### 봇 중지
```bash
# 프로세스 찾기
ps aux | grep "python3 bot.py"

# 봇 중지
pkill -f "python3 bot.py"

# 강제 종료
pkill -9 -f "python3 bot.py"
```

### 테스트 실행
```bash
# 테스트 스크립트 실행 (30초)
python3 test_bot.py
```

## 📊 데이터 분석 관련

### 기본 분석
```bash
# 최근 24시간 데이터 분석
python3 analyze_data.py

# 최근 1시간 데이터 분석
python3 analyze_data.py 1

# 최근 12시간 데이터 분석
python3 analyze_data.py 12

# 최근 48시간 데이터 분석
python3 analyze_data.py 48
```

### CSV 내보내기
```bash
# 분석 + CSV 내보내기
python3 analyze_data.py 24 --export
```

## 💾 데이터베이스 확인

### SQLite DB 직접 조회
```bash
# 데이터베이스 파일 확인
ls -lh logs/price_data.db

# 총 레코드 수 확인
python3 -c "import sqlite3; conn = sqlite3.connect('logs/price_data.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM price_data'); print('총 레코드:', cursor.fetchone()[0]); conn.close()"

# 최근 5개 레코드 확인
python3 -c "import sqlite3; conn = sqlite3.connect('logs/price_data.db'); cursor = conn.cursor(); cursor.execute('SELECT timestamp, market_id, yes_price, no_price, total_cost, arbitrage_opportunity FROM price_data ORDER BY timestamp DESC LIMIT 5'); [print(r) for r in cursor.fetchall()]; conn.close()"

# 아비트라지 기회 수 확인
python3 -c "import sqlite3; conn = sqlite3.connect('logs/price_data.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM price_data WHERE arbitrage_opportunity = 1'); print('아비트라지 기회:', cursor.fetchone()[0]); conn.close()"

# 시장별 통계
python3 -c "import sqlite3; conn = sqlite3.connect('logs/price_data.db'); cursor = conn.cursor(); cursor.execute('SELECT market_id, COUNT(*) as cnt, AVG(total_cost) as avg_cost FROM price_data GROUP BY market_id ORDER BY cnt DESC LIMIT 10'); [print(f'시장: {r[0]}, 기록: {r[1]}, 평균비용: {r[2]:.4f}') for r in cursor.fetchall()]; conn.close()"
```

### SQLite CLI 사용
```bash
# SQLite 대화형 모드
sqlite3 logs/price_data.db

# SQLite에서 유용한 쿼리:
# .tables                    # 테이블 목록
# .schema price_data         # 테이블 구조
# SELECT COUNT(*) FROM price_data;
# SELECT * FROM price_data ORDER BY timestamp DESC LIMIT 10;
# SELECT * FROM price_data WHERE arbitrage_opportunity = 1;
# .quit                      # 종료
```

## 📁 파일 확인

### CSV 파일 확인
```bash
# CSV 파일 크기 확인
ls -lh logs/price_data.csv

# CSV 파일 첫 10줄 확인
head -n 10 logs/price_data.csv

# CSV 파일 마지막 10줄 확인
tail -n 10 logs/price_data.csv

# CSV 파일 총 라인 수 확인
wc -l logs/price_data.csv

# CSV에서 아비트라지 기회만 필터링
grep ",1," logs/price_data.csv | head -n 10
```

### 로그 디렉토리 확인
```bash
# 로그 디렉토리 내용 확인
ls -lh logs/

# 로그 파일 크기 확인
du -sh logs/
```

## 🔍 프로세스 모니터링

### 봇 프로세스 확인
```bash
# 실행 중인 봇 프로세스 확인
ps aux | grep "python3 bot.py" | grep -v grep

# 프로세스 상세 정보
ps -p $(pgrep -f "python3 bot.py") -o pid,ppid,cmd,%mem,%cpu,etime

# 실시간 프로세스 모니터링
watch -n 1 'ps aux | grep "python3 bot.py" | grep -v grep'
```

### 시스템 리소스 확인
```bash
# CPU 및 메모리 사용량
top -p $(pgrep -f "python3 bot.py")

# 또는 htop 사용 (설치되어 있다면)
htop -p $(pgrep -f "python3 bot.py")
```

## 📈 실시간 데이터 모니터링

### 실시간 데이터베이스 모니터링
```bash
# 실시간으로 레코드 수 확인 (5초마다)
watch -n 5 'python3 -c "import sqlite3; conn = sqlite3.connect(\"logs/price_data.db\"); cursor = conn.cursor(); cursor.execute(\"SELECT COUNT(*) FROM price_data\"); print(\"총 레코드:\", cursor.fetchone()[0]); conn.close()"'

# 실시간 아비트라지 기회 모니터링
watch -n 5 'python3 -c "import sqlite3; conn = sqlite3.connect(\"logs/price_data.db\"); cursor = conn.cursor(); cursor.execute(\"SELECT COUNT(*) FROM price_data WHERE arbitrage_opportunity = 1\"); print(\"아비트라지 기회:\", cursor.fetchone()[0]); conn.close()"'
```

### CSV 파일 실시간 모니터링
```bash
# CSV 파일 실시간 모니터링 (tail -f)
tail -f logs/price_data.csv

# 마지막 20줄을 계속 보기
tail -n 20 -f logs/price_data.csv
```

## 🧹 정리 명령어

### 로그 파일 정리
```bash
# 오래된 CSV 백업 후 삭제 (30일 이상)
find logs/ -name "*.csv" -mtime +30 -exec mv {} logs/backup/ \;

# 데이터베이스 백업
cp logs/price_data.db logs/backup/price_data_$(date +%Y%m%d_%H%M%S).db

# 빈 로그 파일 삭제
find logs/ -type f -empty -delete
```

## 🔧 유틸리티 명령어

### Python 환경 확인
```bash
# Python 버전 확인
python3 --version

# 설치된 패키지 확인
pip3 list | grep -E "(pandas|requests|web3|sqlite3)"

# 패키지 재설치
pip3 install -r requirements.txt
```

### 네트워크 테스트
```bash
# Polymarket API 연결 테스트
curl -s "https://gamma-api.polymarket.com/markets?limit=1" | head -n 20

# API 응답 시간 측정
time curl -s "https://gamma-api.polymarket.com/markets?limit=1" > /dev/null
```

## 📝 유용한 조합 명령어

### 봇 상태 한눈에 보기
```bash
# 봇 실행 여부 + 데이터베이스 상태
echo "=== 봇 프로세스 ===" && ps aux | grep "python3 bot.py" | grep -v grep && echo -e "\n=== 데이터베이스 ===" && python3 -c "import sqlite3; conn = sqlite3.connect('logs/price_data.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM price_data'); print('총 레코드:', cursor.fetchone()[0]); cursor.execute('SELECT COUNT(*) FROM price_data WHERE arbitrage_opportunity = 1'); print('아비트라지 기회:', cursor.fetchone()[0]); conn.close()"
```

### 빠른 분석
```bash
# 최근 1시간 데이터 빠른 분석
python3 analyze_data.py 1
```

### 데이터베이스 크기 확인
```bash
# 데이터베이스 파일 크기
du -h logs/price_data.db

# 데이터베이스 내부 통계
sqlite3 logs/price_data.db "SELECT COUNT(*) as total, COUNT(DISTINCT market_id) as markets, MIN(timestamp) as first, MAX(timestamp) as last FROM price_data;"
```
