
import os
import csv
import requests
from pathlib import Path
from dotenv import load_dotenv

# Cargar la clave API
load_dotenv(dotenv_path=Path(__file__).resolve().with_name(".env"))

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")

if not API_KEY:
    raise ValueError("No se ha encontrado la clave API en .env")

# Consultar precios diarios de Apple
url = "https://www.alphavantage.co/query"

params = {
    "function": "TIME_SERIES_DAILY",
    "symbol": "AAPL",
    "outputsize": "compact",
    "apikey": API_KEY
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()

if "Time Series (Daily)" not in data:
    raise ValueError(f"Error de Alpha Vantage: {data}")

prices = data["Time Series (Daily)"]

# Preparar los registros
rows = []

for date, values in prices.items():
    rows.append({
        "ticker": "AAPL",
        "date": date,
        "close": float(values["4. close"])
    })

# Guardar CSV
output = Path(__file__).resolve().parent / "reports" / "alpha_vantage_aapl.csv"
output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["ticker", "date", "close"])
    writer.writeheader()
    writer.writerows(rows)

print("FUENTE: Alpha Vantage")
print("EMPRESA: AAPL")
print("REGISTROS RECIBIDOS:", len(rows))
print("ARCHIVO GUARDADO:", output)
print("\nÚltimos 5 registros:")

for row in rows[:5]:
    print(row)
