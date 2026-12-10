
import hashlib
import json
import tempfile
from pathlib import Path

from common import ROOT
from prepare import read_raw

# Localizamos el snapshot original
manifests = sorted((ROOT / "lake/raw/yahoo").glob("*/manifest.json"))
manifest_original = manifests[-1]

# Trabajamos exclusivamente con una copia temporal
with tempfile.TemporaryDirectory() as temp:
    temp_dir = Path(temp)
    doc = json.loads(manifest_original.read_text(encoding="utf-8"))

    for entry in doc["files"]:
        original = manifest_original.parent / entry["file"]
        data = json.loads(original.read_text(encoding="utf-8"))

        # Introducimos un cierre nulo simulado en AAPL
        if entry["ticker"] == "AAPL":
            data["chart"]["result"][0]["indicators"]["quote"][0]["close"][0] = None

        copied = temp_dir / entry["file"]
        copied.write_text(json.dumps(data), encoding="utf-8")

        # Actualizamos el hash de la copia para superar la comprobación
        entry["sha256"] = hashlib.sha256(copied.read_bytes()).hexdigest()

    manifest_test = temp_dir / "manifest.json"
    manifest_test.write_text(json.dumps(doc), encoding="utf-8")

    # Ejecutamos la lectura con el dato defectuoso
    rows, nulls = read_raw(manifest_test)

    print("PRUEBA DE FALLO CONTROLADO")
    print(f"Registros válidos: {len(rows)}")
    print(f"Cierres nulos detectados: {nulls}")

    assert nulls == 1, "La prueba no ha detectado exactamente un cierre nulo."
    print("RESULTADO: PRUEBA SUPERADA")
