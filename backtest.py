import requests

URL = "https://demo-fapi.binance.com/fapi/v1/klines"

r = requests.get(URL, params={
    "symbol": "BTCUSDT",
    "interval": "15m",
    "limit": 1000
}, timeout=30)
r.raise_for_status()
data = r.json()

bars = [{
    "open": float(x[1]),
    "high": float(x[2]),
    "low": float(x[3]),
    "close": float(x[4])
} for x in data[:-1]]

def ema(values, period):
    result = sum(values[:period]) / period
    k = 2 / (period + 1)
    for v in values[period:]:
        result = v * k + result * (1-k)
    return result

def rsi(values, period=14):
    changes = [values[i] - values[i-1] for i in range(1, len(values))]
    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]
    avg_g = sum(gains[:period]) / period
    avg_l = sum(losses[:period]) / period

    for i in range(period, len(changes)):
        avg_g = (avg_g * (period-1) + gains[i]) / period
        avg_l = (avg_l * (period-1) + losses[i]) / period

    return 100 if avg_l == 0 else 100 - 100 / (1 + avg_g / avg_l)

def signal(values):
    e20 = ema(values, 20)
    e50 = ema(values, 50)
    rv = rsi(values)

    macds = [
        ema(values[:i+1], 12) - ema(values[:i+1], 26)
        for i in range(26, len(values))
    ]
    m = macds[-1]
    s = ema(macds, 9)

    if e20 > e50 and m > s and 50 < rv < 70:
        return "LONG"
    if e20 < e50 and m < s and 30 < rv < 50:
        return "SHORT"
    return None

trades = []
position = None
fee = 0.0005

for i in range(100, len(bars)-1):
    b = bars[i]

    if position:
        side = position["side"]
        stop = position["stop"]
        target = position["target"]

        hit_stop = b["low"] <= stop if side == "LONG" else b["high"] >= stop
        hit_target = b["high"] >= target if side == "LONG" else b["low"] <= target

        exit_price = None
        if hit_stop:
            exit_price = stop
        elif hit_target:
            exit_price = target

        if exit_price is not None:
            direction = 1 if side == "LONG" else -1
            pnl = direction * (exit_price-position["entry"]) / position["entry"]
            pnl -= 2 * fee
            trades.append(pnl)
            position = None

    if position is None:
        closes = [x["close"] for x in bars[:i+1]]
        sig = signal(closes)

        if sig:
            entry = bars[i+1]["open"]
            if sig == "LONG":
                position = {
                    "side": sig,
                    "entry": entry,
                    "stop": entry * 0.99,
                    "target": entry * 1.02
                }
            else:
                position = {
                    "side": sig,
                    "entry": entry,
                    "stop": entry * 1.01,
                    "target": entry * 0.98
                }

# Son mumda hâlâ açık pozisyon varsa son kapanıştan kapat
if position:
    last_price = bars[-1]["close"]
    direction = 1 if position["side"] == "LONG" else -1
    pnl = direction * (last_price-position["entry"]) / position["entry"]
    pnl -= 2 * fee
    trades.append(pnl)

wins = [x for x in trades if x > 0]
losses = [x for x in trades if x <= 0]

equity = 1.0
peak = 1.0
max_drawdown = 0.0

for t in trades:
    equity *= (1+t)
    peak = max(peak, equity)
    drawdown = (peak-equity) / peak
    max_drawdown = max(max_drawdown, drawdown)

gross_profit = sum(x for x in trades if x > 0)
gross_loss = abs(sum(x for x in trades if x < 0))
profit_factor = gross_profit / gross_loss if gross_loss else 0

avg_win = sum(wins)/len(wins) if wins else 0
avg_loss = abs(sum(losses)/len(losses)) if losses else 0
win_rate = len(wins)/len(trades)*100 if trades else 0

print("\n===== BTC BACKTEST 2.0 =====")
print("Tamamlanan islem:", len(trades))
print("Kazanan:", len(wins))
print("Kaybeden:", len(losses))
print("Kazanma orani: %", round(win_rate, 2))
print("Net getiri: %", round((equity-1)*100, 2))
print("Maksimum dusus: %", round(max_drawdown*100, 2))
print("Kar faktoru:", round(profit_factor, 2))
print("Ortalama kazanc: %", round(avg_win*100, 3))
print("Ortalama kayip: %", round(avg_loss*100, 3))
print("Komisyon: islem basi %0.05")
