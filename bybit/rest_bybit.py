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

def get_open_interest(product_type, interval):
    global pair, starttime, endtime
    oi = session.get_open_interest(
        # Product type, expects: linear, inverse
        category=product_type,
        # just the pair from the start
        symbol=pair,
        # Interval time, expects: 5min, 15min, 30min, 1h, 4h, 1d
        intervalTime=interval,
        # the below two are optional, you may add a comment mark next to the lines
        startTime=starttime,
        endTime=endtime,
    )
    if oi != None:
        return oi['result']['list']
    else: 
        return

# exp output: [{'openInterest': '52146.23400000', 'timestamp': '1779408000000'}, {'openInterest': '52153.34400000', 'timestamp': '1779404400000'}]
# first output most recent time
oi = get_open_interest("linear", "1h")
oi_1 = float(oi[0]['openInterest'])
oi_2 = float(oi[1]['openInterest'])
# oi_3 = float(oi[2]['openInterest'])
# oi_4 = float(oi[3]['openInterest'])

if oi_1 != None:
    if oi_1 < oi_2:
        print(f"{pair}'s Open Interest has increased by {oi_2 - oi_1} a {((oi_2 / oi_1) * 100) - 100}% increase over the last from {starttime_utc} to {endtime_utc}")
    elif oi_1 > oi_2:
        print(f"{pair}'s Open Interest has decreased by {oi_1 - oi_2} a {((oi_1 / oi_2) * 100) - 100}% decrease from {starttime_utc} to {endtime_utc}")