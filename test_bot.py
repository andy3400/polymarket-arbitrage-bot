"""
봇 테스트 스크립트
짧은 시간 동안 실행하여 동작 확인
"""
import signal
import sys
from bot import PolyArbitrageBot
import time

# 종료 신호 핸들러
def signal_handler(sig, frame):
    print("\n\n[*] 테스트 종료 중...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

if __name__ == "__main__":
    print("="*60)
    print("🧪 봇 테스트 모드 시작")
    print("="*60)
    print("[*] 테스트는 약 30초 동안 실행됩니다.")
    print("[*] 중단하려면 Ctrl+C를 누르세요.")
    print("-"*60)
    
    # 봇 초기화
    bot = PolyArbitrageBot()
    
    # 시장 목록 가져오기
    print("\n[*] 활성 시장 탐색 중...")
    markets = bot.get_active_markets(limit=5)  # 테스트용으로 5개만
    
    if not markets:
        print("[✗] 시장을 찾을 수 없습니다.")
        sys.exit(1)
    
    print(f"[✓] {len(markets)}개 시장 발견")
    for i, market in enumerate(markets[:3], 1):
        print(f"  {i}. {market['question'][:60]}")
    
    # 테스트 실행
    print(f"\n[*] {len(markets)}개 시장 모니터링 시작...")
    print("[*] 각 시장의 가격을 조회하고 데이터를 저장합니다.\n")
    
    start_time = time.time()
    test_duration = 30  # 30초 테스트
    scan_count = 0
    
    try:
        while time.time() - start_time < test_duration:
            opportunities_found = 0
            
            for market in markets:
                try:
                    if bot.monitor_market(market['id'], market['question']):
                        opportunities_found += 1
                except Exception as e:
                    print(f"[✗] 시장 모니터링 오류 ({market['id']}): {e}")
                    continue
                
                # 짧은 딜레이
                time.sleep(0.5)
            
            scan_count += 1
            elapsed = time.time() - start_time
            remaining = test_duration - elapsed
            
            if scan_count % 3 == 0:  # 3번 스캔마다 상태 출력
                print(f"\n[📊] 스캔 {scan_count}회 완료 (경과: {elapsed:.1f}초, 남은 시간: {remaining:.1f}초)")
            
            time.sleep(bot.scan_interval)
    
    except KeyboardInterrupt:
        pass
    
    # 최종 통계
    elapsed_time = time.time() - start_time
    print("\n" + "="*60)
    print("📊 테스트 결과")
    print("="*60)
    print(f"실행 시간: {elapsed_time:.1f}초")
    print(f"스캔 횟수: {scan_count}회")
    print(f"모니터링 시장 수: {len(markets)}개")
    
    # 데이터베이스 통계
    if bot.logger:
        import sqlite3
        import os
        from config import DB_LOG_FILE
        
        if os.path.exists(DB_LOG_FILE):
            conn = sqlite3.connect(DB_LOG_FILE)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM price_data')
            total_records = cursor.fetchone()[0]
            cursor.execute('SELECT COUNT(*) FROM price_data WHERE arbitrage_opportunity = 1')
            opportunities = cursor.fetchone()[0]
            conn.close()
            
            print(f"\n데이터베이스 통계:")
            print(f"  총 기록 수: {total_records}건")
            print(f"  아비트라지 기회: {opportunities}건")
    
    print("\n[✓] 테스트 완료!")
    print("="*60)
