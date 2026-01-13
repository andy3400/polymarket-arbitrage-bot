"""
저장된 가격 데이터 분석 스크립트
CSV 및 SQLite DB에서 아비트라지 기회 통계를 분석
"""
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from config import DB_LOG_FILE, CSV_LOG_FILE
import os


def analyze_arbitrage_opportunities(hours: int = 24):
    """아비트라지 기회 분석"""
    if not os.path.exists(DB_LOG_FILE):
        print(f"[✗] 데이터베이스 파일을 찾을 수 없습니다: {DB_LOG_FILE}")
        print("[*] 봇을 먼저 실행하여 데이터를 수집하세요.")
        return
    
    conn = sqlite3.connect(DB_LOG_FILE)
    
    # 최근 N시간 데이터 조회
    query = '''
        SELECT 
            COUNT(*) as total_records,
            SUM(CASE WHEN arbitrage_opportunity = 1 THEN 1 ELSE 0 END) as opportunities,
            AVG(CASE WHEN arbitrage_opportunity = 1 THEN potential_profit ELSE NULL END) as avg_profit,
            MAX(CASE WHEN arbitrage_opportunity = 1 THEN potential_profit ELSE NULL END) as max_profit,
            MIN(CASE WHEN arbitrage_opportunity = 1 THEN potential_profit ELSE NULL END) as min_profit,
            COUNT(DISTINCT CASE WHEN arbitrage_opportunity = 1 THEN market_id ELSE NULL END) as unique_markets,
            AVG(total_cost) as avg_total_cost,
            MIN(total_cost) as min_total_cost
        FROM price_data
        WHERE timestamp >= datetime('now', '-' || ? || ' hours')
    '''
    
    cursor = conn.cursor()
    cursor.execute(query, (hours,))
    result = cursor.fetchone()
    
    print("="*60)
    print(f"📊 아비트라지 기회 분석 (최근 {hours}시간)")
    print("="*60)
    
    if result and result[0] > 0:
        total_records, opportunities, avg_profit, max_profit, min_profit, unique_markets, avg_cost, min_cost = result
        
        print(f"\n📈 전체 통계:")
        print(f"    총 기록 수: {total_records:,}개")
        print(f"    아비트라지 기회: {opportunities:,}회 ({opportunities/total_records*100:.2f}%)")
        
        if opportunities > 0:
            print(f"\n💰 수익 분석:")
            print(f"    평균 수익률: {avg_profit*100:.4f}%")
            print(f"    최대 수익률: {max_profit*100:.4f}%")
            print(f"    최소 수익률: {min_profit*100:.4f}%")
            print(f"    고유 시장 수: {unique_markets}개")
        
        print(f"\n💵 가격 분석:")
        print(f"    평균 총 비용: ${avg_cost:.4f}")
        print(f"    최소 총 비용: ${min_cost:.4f}")
        
        # 시간대별 분포 분석
        print(f"\n⏰ 시간대별 분포:")
        time_query = '''
            SELECT 
                strftime('%H', timestamp) as hour,
                COUNT(*) as count,
                SUM(CASE WHEN arbitrage_opportunity = 1 THEN 1 ELSE 0 END) as opportunities
            FROM price_data
            WHERE timestamp >= datetime('now', '-' || ? || ' hours')
            GROUP BY hour
            ORDER BY hour
        '''
        cursor.execute(time_query, (hours,))
        time_results = cursor.fetchall()
        
        for hour, count, opps in time_results:
            if count > 0:
                print(f"    {hour:>2}시: {opps:>4}회 / {count:>6}건 ({opps/count*100:>5.2f}%)")
        
        # 상위 시장 분석
        print(f"\n🏆 아비트라지 기회가 가장 많은 시장 (Top 10):")
        market_query = '''
            SELECT 
                market_id,
                market_question,
                COUNT(*) as opportunities,
                AVG(potential_profit) as avg_profit,
                MAX(potential_profit) as max_profit
            FROM price_data
            WHERE arbitrage_opportunity = 1
            AND timestamp >= datetime('now', '-' || ? || ' hours')
            GROUP BY market_id, market_question
            ORDER BY opportunities DESC
            LIMIT 10
        '''
        cursor.execute(market_query, (hours,))
        market_results = cursor.fetchall()
        
        if market_results:
            for i, (market_id, question, opps, avg_p, max_p) in enumerate(market_results, 1):
                question_short = (question[:50] + '...') if question and len(question) > 50 else (question or market_id)
                print(f"    {i:>2}. {question_short}")
                print(f"        기회: {opps}회 | 평균 수익: {avg_p*100:.4f}% | 최대 수익: {max_p*100:.4f}%")
        else:
            print("    아비트라지 기회가 없습니다.")
    
    else:
        print("\n[!] 분석할 데이터가 없습니다.")
        print(f"[*] 최근 {hours}시간 동안 기록된 데이터가 없습니다.")
    
    conn.close()
    print("\n" + "="*60)


def export_to_csv(output_file: str = None, hours: int = 24):
    """SQLite DB 데이터를 CSV로 내보내기"""
    if not os.path.exists(DB_LOG_FILE):
        print(f"[✗] 데이터베이스 파일을 찾을 수 없습니다: {DB_LOG_FILE}")
        return
    
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"./logs/export_{timestamp}.csv"
    
    conn = sqlite3.connect(DB_LOG_FILE)
    
    query = '''
        SELECT 
            timestamp,
            market_id,
            market_question,
            yes_price,
            no_price,
            total_cost,
            arbitrage_opportunity,
            potential_profit,
            yes_ask_price,
            no_ask_price,
            yes_bid_price,
            no_bid_price
        FROM price_data
        WHERE timestamp >= datetime('now', '-' || ? || ' hours')
        ORDER BY timestamp DESC
    '''
    
    df = pd.read_sql_query(query, conn, params=(hours,))
    df.to_csv(output_file, index=False, encoding='utf-8')
    
    print(f"[✓] 데이터를 CSV로 내보냈습니다: {output_file}")
    print(f"    총 {len(df)}건의 기록")
    
    conn.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        hours = int(sys.argv[1])
    else:
        hours = 24
    
    analyze_arbitrage_opportunities(hours)
    
    # CSV 내보내기 옵션
    if len(sys.argv) > 2 and sys.argv[2] == "--export":
        export_to_csv(hours=hours)
