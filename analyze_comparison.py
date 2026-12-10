
import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent

# Archivos de las dos fuentes
yahoo_file = ROOT / "lake" / "clean" / "prices.csv"
alpha_file = ROOT / "reports" / "alpha_vantage_aapl.csv"

# Leer Yahoo Finance
yahoo_prices = {}

with yahoo_file.open(encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        if row["ticker"] == "AAPL":
            yahoo_prices[row["date"]] = float(row["close"])

# Leer Alpha Vantage
alpha_prices = {}

with alpha_file.open(encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        alpha_prices[row["date"]] = float(row["close"])

# Buscar fechas coincidentes
common_dates = sorted(set(yahoo_prices) & set(alpha_prices))

if not common_dates:
    raise ValueError("No existen fechas coincidentes entre las fuentes.")

# Comparar precios
comparison = []

for date in common_dates:
    yahoo = yahoo_prices[date]
    alpha = alpha_prices[date]

    difference = alpha - yahoo
    absolute_difference = abs(difference)
    percentage_difference = absolute_difference / yahoo * 100

    comparison.append({
        "ticker": "AAPL",
        "date": date,
        "yahoo_close": round(yahoo, 4),
        "alpha_vantage_close": round(alpha, 4),
        "difference": round(difference, 4),
        "absolute_difference": round(absolute_difference, 4),
        "percentage_difference": round(percentage_difference, 6)
    })

# Guardar resultados
output = ROOT / "reports" / "source_comparison.csv"

with output.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=comparison[0].keys())
    writer.writeheader()
    writer.writerows(comparison)

# Calcular estadísticas
differences = [row["absolute_difference"] for row in comparison]
percentages = [row["percentage_difference"] for row in comparison]

print("COMPARACIÓN DE FUENTES FINANCIERAS")
print("----------------------------------")
print("Empresa: AAPL")
print("Registros de Yahoo:", len(yahoo_prices))
print("Registros de Alpha Vantage:", len(alpha_prices))
print("Fechas coincidentes:", len(comparison))
print()
print("Diferencia absoluta media:", round(mean(differences), 6), "USD")
print("Diferencia absoluta máxima:", round(max(differences), 6), "USD")
print("Diferencia porcentual media:", round(mean(percentages), 6), "%")
print()
print("Primeros 5 registros comparados:")

for row in comparison[:5]:
    print(row)

print()
print("Archivo generado:", output)
