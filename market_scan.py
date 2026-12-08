import requests

url = "https://demo-fapi.binance.com/fapi/v1/ticker/24hr"

try:
    r = requests.get(url, timeout=30)
    r.raise_for_status()

    coins = r.json()
    coins = [c for c in coins if c["symbol"].endswith("USDT")]
    coins.sort(key=lambda c: float(c["quoteVolume"]), reverse=True)

    print("BINANCE PIYASA TARAMASI")
    print("------------------------")

    for c in coins[:15]:
        print(c["symbol"], c["lastPrice"],
              "Degisim: %" + c["priceChangePercent"])

except Exception as e:
    print("HATA:", e)
