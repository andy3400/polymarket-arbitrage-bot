"""
폴리마켓 아비트라지 봇 메인 코드
Yes/No 티켓 가격 합이 1.0 미만일 때 아비트라지 기회를 포착하고 실행
"""
import time
import requests
import asyncio
from typing import Optional, List, Dict, Any
from datetime import datetime
from web3 import Web3
from eth_account import Account

from config import (
    GAMMA_API_URL,
    CLOB_API_URL,
    MIN_PROFIT_MARGIN,
    SCAN_INTERVAL,
    MAX_MARKETS_TO_MONITOR,
    PRIVATE_KEY,
    POLYGON_RPC_URL,
    ENABLE_DATA_LOGGING,
    CSV_LOG_FILE,
    DB_LOG_FILE,
    MIN_TRADE_SIZE,
    MAX_SLIPPAGE
)
from data_logger import DataLogger


class PolyArbitrageBot:
    """폴리마켓 아비트라지 봇"""
    
    def __init__(self, market_ids: Optional[List[str]] = None):
        """
        Args:
            market_ids: 모니터링할 시장 ID 리스트. None이면 활성 시장 자동 탐색
        """
        self.market_ids = market_ids or []
        self.min_profit_margin = MIN_PROFIT_MARGIN
        self.scan_interval = SCAN_INTERVAL
        
        # 데이터 로거 초기화
        self.logger = None
        if ENABLE_DATA_LOGGING:
            self.logger = DataLogger(CSV_LOG_FILE, DB_LOG_FILE)
        
        # Web3 초기화 (실제 거래용)
        self.web3 = None
        self.account = None
        if PRIVATE_KEY:
            try:
                self.web3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL))
                self.account = Account.from_key(PRIVATE_KEY)
                print(f"[✓] 지갑 연결 완료: {self.account.address}")
            except Exception as e:
                print(f"[!] Web3 초기화 실패: {e}")
                print("[!] 데이터 로깅 모드로만 실행됩니다.")
    
    def get_active_markets(self, limit: int = MAX_MARKETS_TO_MONITOR) -> List[Dict[str, Any]]:
        """활성 시장 목록 조회"""
        try:
            # Gamma API를 통해 활성 시장 조회
            params = {
                'active': 'true',
                'closed': 'false',
                'limit': limit
            }
            response = requests.get(f"{GAMMA_API_URL}/markets", params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # API 응답이 리스트로 직접 반환됨
            if isinstance(data, dict):
                market_list = data.get('data', [])
            else:
                market_list = data
            
            markets = []
            for market in market_list:
                # active와 closed 필드가 없을 수 있으므로 기본값 처리
                is_active = market.get('active', True)
                is_closed = market.get('closed', False)
                
                if is_active and not is_closed:
                    markets.append({
                        'id': str(market.get('id', '')),
                        'question': market.get('question', ''),
                        'slug': market.get('slug', '')
                    })
            
            print(f"[✓] {len(markets)}개의 활성 시장 발견")
            return markets[:limit]
        
        except Exception as e:
            print(f"[✗] 시장 목록 조회 실패: {e}")
            return []
    
    def get_market_orderbook(self, market_id: str) -> Optional[Dict[str, Any]]:
        """시장의 호가창 데이터 조회 (CLOB API)"""
        try:
            # CLOB API를 통해 호가창 조회
            response = requests.get(
                f"{CLOB_API_URL}/book",
                params={'market': market_id},
                timeout=5
            )
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            print(f"[✗] 호가창 조회 실패 ({market_id}): {e}")
            return None
    
    def get_market_prices(self, market_id: str) -> Optional[Dict[str, float]]:
        """시장의 Yes/No 티켓 가격 조회"""
        try:
            # Gamma API를 통해 시장 정보 조회
            response = requests.get(
                f"{GAMMA_API_URL}/markets/{market_id}",
                timeout=5
            )
            response.raise_for_status()
            market_data = response.json()
            
            # 호가창 데이터도 함께 조회
            orderbook = self.get_market_orderbook(market_id)
            
            # Yes/No 티켓 가격 추출
            # 실제 API 응답 구조에 따라 조정 필요
            yes_price = None
            no_price = None
            yes_ask = None
            no_ask = None
            yes_bid = None
            no_bid = None
            
            # Gamma API에서 가격 추출 시도
            if 'outcomePrices' in market_data and 'outcomes' in market_data:
                import json
                # outcomePrices와 outcomes가 JSON 문자열일 수 있으므로 파싱
                prices_raw = market_data['outcomePrices']
                outcomes_raw = market_data['outcomes']
                
                if isinstance(prices_raw, str):
                    prices = json.loads(prices_raw)
                else:
                    prices = prices_raw
                
                if isinstance(outcomes_raw, str):
                    outcomes = json.loads(outcomes_raw)
                else:
                    outcomes = outcomes_raw
                
                if len(prices) >= 2 and len(outcomes) >= 2:
                    # outcomes 리스트에서 Yes/No 인덱스 찾기
                    for i, outcome in enumerate(outcomes):
                        if outcome == 'Yes' and i < len(prices):
                            yes_price = float(prices[i])
                        elif outcome == 'No' and i < len(prices):
                            no_price = float(prices[i])
            
            # CLOB API에서 호가 추출 시도
            if orderbook:
                # 실제 CLOB API 응답 구조에 맞게 파싱 필요
                # 여기서는 예시 구조로 작성
                pass
            
            # 가격이 없으면 기본값 사용 (실제 운영시에는 에러 처리 필요)
            if yes_price is None or no_price is None:
                # 대안: 시장 데이터에서 직접 계산
                if 'tokens' in market_data:
                    tokens = market_data['tokens']
                    for token in tokens:
                        if token.get('outcome') == 'Yes':
                            yes_price = float(token.get('price', 0.5))
                        elif token.get('outcome') == 'No':
                            no_price = float(token.get('price', 0.5))
            
            if yes_price is None or no_price is None:
                return None
            
            return {
                'yes_price': yes_price,
                'no_price': no_price,
                'yes_ask': yes_ask or yes_price,
                'no_ask': no_ask or no_price,
                'yes_bid': yes_bid or yes_price,
                'no_bid': no_bid or no_price
            }
        
        except Exception as e:
            print(f"[✗] 가격 조회 실패 ({market_id}): {e}")
            return None
    
    def check_arbitrage(self, yes_price: float, no_price: float) -> tuple[bool, float]:
        """
        아비트라지 기회 확인
        
        Returns:
            (기회 존재 여부, 예상 수익률)
        """
        total_cost = yes_price + no_price
        if total_cost < (1.0 - self.min_profit_margin):
            profit = 1.0 - total_cost
            return True, profit
        return False, 0.0
    
    def execute_trade(self, market_id: str, yes_price: float, no_price: float) -> bool:
        """
        아비트라지 거래 실행
        
        실제 구현을 위해서는:
        1. CLOB API를 통한 주문 서명 및 전송
        2. Web3를 통한 트랜잭션 전송
        3. 주문 상태 확인 및 슬리피지 체크
        
        현재는 시뮬레이션 모드
        """
        if not self.account or not self.web3:
            print("[!] 지갑이 연결되지 않아 거래를 실행할 수 없습니다.")
            return False
        
        try:
            # 실제 구현 예시:
            # 1. Yes 티켓 매수 주문 생성
            # 2. No 티켓 매수 주문 생성
            # 3. 두 주문을 동시에 전송 (Atomic Arbitrage)
            # 4. 주문 상태 확인
            
            print(f"[*] 거래 실행 시뮬레이션:")
            print(f"    시장 ID: {market_id}")
            print(f"    Yes 티켓 매수: ${yes_price:.4f}")
            print(f"    No 티켓 매수: ${no_price:.4f}")
            print(f"    총 비용: ${yes_price + no_price:.4f}")
            print(f"    예상 수익: ${1.0 - (yes_price + no_price):.4f}")
            
            # 실제 구현시 여기에 CLOB API 호출 코드 추가
            # from py_clob_client.client import ClobClient
            # client = ClobClient(...)
            # client.create_order(...)
            
            return True
        
        except Exception as e:
            print(f"[✗] 거래 실행 실패: {e}")
            return False
    
    def monitor_market(self, market_id: str, market_question: str = ""):
        """단일 시장 모니터링"""
        prices = self.get_market_prices(market_id)
        
        if not prices:
            return False
        
        yes_price = prices['yes_price']
        no_price = prices['no_price']
        
        # 데이터 로깅
        if self.logger:
            self.logger.log_price_data(
                market_id=market_id,
                market_question=market_question,
                yes_price=yes_price,
                no_price=no_price,
                yes_ask=prices.get('yes_ask'),
                no_ask=prices.get('no_ask'),
                yes_bid=prices.get('yes_bid'),
                no_bid=prices.get('no_bid'),
                min_profit_margin=self.min_profit_margin
            )
        
        # 아비트라지 기회 확인
        has_opportunity, profit = self.check_arbitrage(yes_price, no_price)
        
        if has_opportunity:
            print(f"\n{'='*60}")
            print(f"[🎯] 아비트라지 기회 발견!")
            print(f"    시장: {market_question or market_id}")
            print(f"    Yes 가격: ${yes_price:.4f}")
            print(f"    No 가격: ${no_price:.4f}")
            print(f"    총 비용: ${yes_price + no_price:.4f}")
            print(f"    예상 수익: ${profit:.4f} ({profit*100:.2f}%)")
            print(f"{'='*60}\n")
            
            # 거래 실행
            if self.account:
                self.execute_trade(market_id, yes_price, no_price)
        
        return has_opportunity
    
    def run(self):
        """봇 실행 메인 루프"""
        print("="*60)
        print("폴리마켓 아비트라지 봇 시작")
        print("="*60)
        
        # 시장 목록 가져오기
        if not self.market_ids:
            print("[*] 활성 시장 탐색 중...")
            markets = self.get_active_markets()
            self.market_ids = [m['id'] for m in markets]
            market_questions = {m['id']: m['question'] for m in markets}
        else:
            market_questions = {mid: "" for mid in self.market_ids}
        
        if not self.market_ids:
            print("[✗] 모니터링할 시장이 없습니다.")
            return
        
        print(f"[✓] {len(self.market_ids)}개 시장 모니터링 시작")
        print(f"[*] 최소 수익률: {self.min_profit_margin*100:.1f}%")
        print(f"[*] 스캔 간격: {self.scan_interval}초")
        print(f"[*] 데이터 로깅: {'활성화' if ENABLE_DATA_LOGGING else '비활성화'}")
        print("-"*60)
        
        try:
            while True:
                opportunities_found = 0
                
                for market_id in self.market_ids:
                    try:
                        if self.monitor_market(market_id, market_questions.get(market_id, "")):
                            opportunities_found += 1
                    except KeyboardInterrupt:
                        raise
                    except Exception as e:
                        print(f"[✗] 시장 모니터링 오류 ({market_id}): {e}")
                        continue
                
                # 통계 출력 (주기적으로)
                if self.logger and opportunities_found == 0:
                    # 10분마다 통계 출력
                    if int(time.time()) % 600 == 0:
                        stats = self.logger.get_arbitrage_statistics(hours=24)
                        if stats['total_opportunities'] > 0:
                            print(f"\n[📊] 최근 24시간 통계:")
                            print(f"    아비트라지 기회: {stats['total_opportunities']}회")
                            print(f"    평균 수익률: {stats['avg_profit']*100:.2f}%")
                            print(f"    최대 수익률: {stats['max_profit']*100:.2f}%")
                            print(f"    고유 시장 수: {stats['unique_markets']}개\n")
                
                time.sleep(self.scan_interval)
        
        except KeyboardInterrupt:
            print("\n\n[*] 봇 종료 중...")
            if self.logger:
                stats = self.logger.get_arbitrage_statistics(hours=24)
                print(f"\n[📊] 최종 통계:")
                print(f"    아비트라지 기회: {stats['total_opportunities']}회")
                print(f"    평균 수익률: {stats['avg_profit']*100:.2f}%")
            print("[✓] 봇 종료 완료")


if __name__ == "__main__":
    # 사용 예시
    # 특정 시장만 모니터링하려면:
    # bot = PolyArbitrageBot(market_ids=["market-id-1", "market-id-2"])
    
    # 모든 활성 시장 모니터링:
    bot = PolyArbitrageBot()
    bot.run()
