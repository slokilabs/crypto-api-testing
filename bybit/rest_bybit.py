from pybit.unified_trading import HTTP
import pandas as pd
from datetime import datetime, timezone, timedelta
from time import sleep as sleep

# calculate server response time
session = HTTP(testnet=False)

utc8 = timezone(timedelta(hours=8))
now = datetime.now(utc8)
print(f"Request made at {now}")

server_time_raw = session.get_server_time()

if server_time_raw["retMsg"] == "OK":
    unix_s = float(server_time_raw["result"]["timeSecond"])

server_time_UTC = pd.to_datetime(unix_s, unit='s', utc=True)
server_time_UTC8 = server_time_UTC.tz_convert("Asia/Shanghai")
print(f"Bybit Responds At: {server_time_UTC8}")  # 2024-05-19 00:00:00+00:00

while True:
    sleep(0.1)