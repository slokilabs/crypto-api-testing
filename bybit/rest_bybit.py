from pybit.unified_trading import HTTP
import pandas as pd
from datetime import datetime, timezone, timedelta
from time import sleep as sleep
import bybit_symbols as b

# REPLACE b.xxx with what other pairs are available in the bybit_symbols file
pair = b.btc

# calculate server response time
session = HTTP(testnet=False)

utc8 = timezone(timedelta(hours=8))
now = datetime.now(utc8)
print(f"Request made at {now}")

def unix_to_utc8(unix_n):
    # convert unix to datetime
    server_time_UTC = pd.to_datetime(unix_n, unit='ms', utc=True)
    # convert UTC date time to UTC+8
    server_time_UTC8 = server_time_UTC.tz_convert("Asia/Shanghai")
    return server_time_UTC8

def utc8_to_unix(time_str):
    # Parse the string into a Timestamp and localize to UTC+8
    dt = pd.Timestamp(time_str).tz_localize("Asia/Shanghai")
    # Convert to UTC
    dt_utc = dt.tz_convert("UTC")
    # Convert to Unix timestamp (seconds since epoch)
    unix = (dt_utc - pd.Timestamp("1970-01-01", tz="UTC")) / pd.Timedelta("1ms")
    return unix

server_time_raw = session.get_server_time()

if server_time_raw["retMsg"] == "OK":
    unix_n = float(server_time_raw["result"]["timeNano"])

# times are in 24 hr
starttime_utc = "2026-05-25 12:00:00"
endtime_utc = "2026-05-25 13:00:00"
starttime=int(utc8_to_unix(starttime_utc))
endtime=int(utc8_to_unix(endtime_utc))
