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

# only takes a float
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
starttime = int(utc8_to_unix("2026-06-09 13:30:00"))
endtime = int(utc8_to_unix("2026-06-09 14:30:00"))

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
oi_list = []
# call function
oi = get_open_interest("linear", "15min")
for data in oi:
    if oi != None:
        # add the open interest value and timestamp to a list
        oi_list.append((float(data['openInterest']), str(unix_to_utc8(int(data['timestamp'])))))
        # output: [(53737.291, '2026-06-08 07:00:00+08:00'), (56713.108, '2026-06-08 06:00:00+08:00'), (56934.768, '2026-06-08 05:00:00+08:00')]
oi_list.reverse() # reverse so most recent time is last
for i in range(len(oi_list) - 1):
    # If OI has increased/decreased from last timestamp, display percentage and contract increase/decrease
    if oi_list[i][0] > oi_list[i+1][0]:
        print(f"The Open Interest at {oi_list[i+1][1]} Decreased By {abs(((oi_list[i+1][0] / oi_list[i][0]) * 100) - 100)}%, and {(oi_list[i+1][0] - oi_list[i][0])} contracts")
    if oi_list[i][0] < oi_list[i+1][0]:
        print(f"The Open Interest at {oi_list[i+1][1]} Increased By {((oi_list[i+1][0] / oi_list[i][0]) * 100) - 100}%, and {(oi_list[i+1][0] - oi_list[i][0])} contracts")
# show the most recent (closing) OI
print(f"Closing OI for {pair} is now at: {oi_list[-1][0]}")