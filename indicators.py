import requests

URL = "https://demo-fapi.binance.com/fapi/v1/klines"

r = requests.get(URL, params={
    "symbol": "BTCUSDT",
    "interval": "15m",
    "limit": 100
}, timeout=20)

r.raise_for_status()
data = r.json()

# Son tamamlanmis mumlari kullan
candles = data[:-1]
closes = [float(c[4]) for c in candles]

def ema(values, period):
    result = sum(values[:period]) / period
    k = 2 / (period + 1)

    for value in values[period:]:
        result = value * k + result * (1-k)

    return result

def rsi(values, period=14):
    changes = [values[i] - values[i-1]
               for i in range(1, len(values))]

    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(changes)):
        avg_gain = (avg_gain * (period-1) + gains[i]) / period
        avg_loss = (avg_loss * (period-1) + losses[i]) / period

    if avg_loss == 0:
        return 100

    return 100 - (100 / (1 + avg_gain / avg_loss))

ema20 = ema(closes, 20)
ema50 = ema(closes, 50)
rsi_value = rsi(closes)

macd_values = [
    ema(closes[:i+1], 12) - ema(closes[:i+1], 26)
    for i in range(26, len(closes))
]

macd = macd_values[-1]
signal = ema(macd_values, 9)

print("\n===== BTCUSDT ANALIZ =====")
print("Fiyat:", closes[-1])
print("EMA 20:", round(ema20, 2))
print("EMA 50:", round(ema50, 2))
print("RSI:", round(rsi_value, 2))
print("MACD:", round(macd, 4))
print("MACD Signal:", round(signal, 4))

if ema20 > ema50 and macd > signal and 50 < rsi_value < 70:
    print("\nLONG ADAYI")

elif ema20 < ema50 and macd < signal and 30 < rsi_value < 50:
    print("\nSHORT ADAYI")

else:
    print("\nBEKLE - NET SINYAL YOK")
