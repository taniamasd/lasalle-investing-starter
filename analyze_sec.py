import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
source = ROOT / "reports" / "sec_edgar_aapl.csv"

records = defaultdict(list)

with source.open(encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        records[row["concept"]].append(row)

print("RESUMEN DE SEC EDGAR")
print("====================")
print("Empresa: Apple Inc.")
print("Total de registros:", sum(len(items) for items in records.values()))

for concept, items in sorted(records.items()):
    print(f"\nConcepto: {concept}")
    print("Registros:", len(items))

    # Mostrar los 3 registros con fecha contable más reciente
    latest = sorted(
        items,
        key=lambda row: row["date"],
        reverse=True
    )[:3]

    for row in latest:
        value = float(row["value"])

        if row["unit"] == "USD":
            value_millions = value / 1_000_000
            print(
                f"  Fecha: {row['date']} | "
                f"Valor: {value_millions:,.2f} millones USD | "
                f"Informe: {row['form']} | "
                f"Publicado: {row['filed']}"
            )
