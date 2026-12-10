
import csv
import json
import requests
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Identificador oficial de Apple en SEC EDGAR
CIK = "0000320193"

url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json"

# La SEC exige identificar al cliente mediante User-Agent.
# Sustituye el correo por uno de contacto válido.
headers = {
    "User-Agent": "LaSalleInvestingRA1 tania.maseda@gracia.lasalle.cat",
    "Accept-Encoding": "gzip, deflate",
    "Host": "data.sec.gov"
}

response = requests.get(url, headers=headers, timeout=60)
response.raise_for_status()

data = response.json()

# Guardar la respuesta original
raw_dir = ROOT / "lake" / "raw" / "sec_edgar"
raw_dir.mkdir(parents=True, exist_ok=True)

raw_file = raw_dir / "CIK0000320193.json"

with raw_file.open("w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=2)

# Obtener los datos contables US-GAAP
facts = data["facts"]["us-gaap"]

# Conceptos que queremos estudiar
concepts = {
    "RevenueFromContractWithCustomerExcludingAssessedTax": "revenue",
    "NetIncomeLoss": "net_income",
    "Assets": "assets"
}

rows = []

for concept, label in concepts.items():

    if concept not in facts:
        print(f"Concepto no disponible: {concept}")
        continue

    units = facts[concept]["units"]

    # Apple suele declarar estos conceptos en USD
    unit = "USD" if "USD" in units else next(iter(units))

    for item in units[unit]:
        rows.append({
            "company": data["entityName"],
            "concept": label,
            "date": item.get("end"),
            "value": item.get("val"),
            "unit": unit,
            "form": item.get("form"),
            "filed": item.get("filed"),
            "fiscal_year": item.get("fy"),
            "fiscal_period": item.get("fp")
        })

# Guardar los datos estructurados
output = ROOT / "reports" / "sec_edgar_aapl.csv"
output.parent.mkdir(parents=True, exist_ok=True)

if not rows:
    raise ValueError("No se han encontrado datos financieros.")

with output.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("FUENTE: SEC EDGAR")
print("EMPRESA:", data["entityName"])
print("CONCEPTOS FINANCIEROS:", len(concepts))
print("REGISTROS OBTENIDOS:", len(rows))
print("ARCHIVO RAW:", raw_file)
print("ARCHIVO CSV:", output)

print("\nÚltimos registros:")

for row in rows[-5:]:
    print(row)
