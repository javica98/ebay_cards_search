"""Genera un bundle de certificados combinando certifi + el almacén de Windows.

Necesario en máquinas donde un antivirus/proxy hace inspección TLS con su propio
certificado raíz: ese root está en el almacén de Windows pero no en el bundle de
Mozilla que usa certifi, así que curl_cffi (usado por el scraper de eBay) lo
rechaza por defecto. Ejecutar una vez: python scripts/build_ca_bundle.py
"""

import subprocess
import sys
from pathlib import Path

import certifi

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "combined_ca_bundle.pem"

POWERSHELL_EXPORT = """
$certs = Get-ChildItem -Path Cert:\\LocalMachine\\Root, Cert:\\CurrentUser\\Root
foreach ($cert in $certs) {
    $b64 = [Convert]::ToBase64String($cert.RawData, [Base64FormattingOptions]::InsertLineBreaks)
    "-----BEGIN CERTIFICATE-----"
    $b64
    "-----END CERTIFICATE-----"
}
"""


def main() -> None:
    if sys.platform != "win32":
        print("Este script solo es necesario en Windows. En otros sistemas, certifi suele bastar.")
        return

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", POWERSHELL_EXPORT],
        capture_output=True,
        text=True,
        check=True,
    )

    with open(certifi.where(), "rb") as f:
        certifi_certs = f.read()

    with open(OUTPUT_PATH, "wb") as out:
        out.write(certifi_certs)
        out.write(b"\n")
        out.write(result.stdout.encode("utf-8"))

    print(f"Bundle escrito en {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
