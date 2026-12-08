import requests

BASE_URL = "https://demo-fapi.binance.com"

try:
    response = requests.get(
        BASE_URL + "/fapi/v1/ping",
        timeout=15
    )
    response.raise_for_status()

    print("BINANCE FUTURES TESTNET BAGLANTISI BASARILI!")

    price = requests.get(
        BASE_URL + "/fapi/v1/ticker/price",
        params={"symbol": "BTCUSDT"},
        timeout=15
    )
    price.raise_for_status()

    print("BTCUSDT FIYATI:", price.json()["price"])

except Exception as error:
    print("BAGLANTI HATASI:", error)
