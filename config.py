"""
폴리마켓 아비트라지 봇 설정 파일
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API 엔드포인트
GAMMA_API_URL = "https://gamma-api.polymarket.com"
CLOB_API_URL = "https://clob.polymarket.com"
DATA_API_URL = "https://data-api.polymarket.com"

# WebSocket 엔드포인트 (실시간 데이터용)
WS_CLOB_URL = "wss://clob-ws.polymarket.com"

# 봇 설정
MIN_PROFIT_MARGIN = float(os.getenv("MIN_PROFIT_MARGIN", "0.01"))  # 최소 1% 수익 구간
SCAN_INTERVAL = float(os.getenv("SCAN_INTERVAL", "1.0"))  # 스캔 간격 (초)
MAX_MARKETS_TO_MONITOR = int(os.getenv("MAX_MARKETS_TO_MONITOR", "100"))  # 동시 모니터링 시장 수

# Web3 설정 (실제 거래용)
PRIVATE_KEY = os.getenv("PRIVATE_KEY", "")  # 지갑 프라이빗 키 (환경 변수에서 로드)
POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL", "https://polygon-rpc.com")

# 데이터 로거 설정
ENABLE_DATA_LOGGING = os.getenv("ENABLE_DATA_LOGGING", "true").lower() == "true"
LOG_DIR = os.getenv("LOG_DIR", "./logs")
CSV_LOG_FILE = os.path.join(LOG_DIR, "price_data.csv")
DB_LOG_FILE = os.path.join(LOG_DIR, "price_data.db")

# 거래 설정
MIN_TRADE_SIZE = float(os.getenv("MIN_TRADE_SIZE", "0.01"))  # 최소 거래 금액
MAX_SLIPPAGE = float(os.getenv("MAX_SLIPPAGE", "0.01"))  # 최대 슬리피지 (1%)
