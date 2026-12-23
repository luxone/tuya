#!/usr/bin/env python3

import tinytuya
import json
import getpass

# Configurazione termostato CasaCesare
DEVICE_ID = "80160345483fda713c07"
DEVICE_IP = "192.168.1.23"
VERSION = 3.3

LOCAL_KEY = getpass.getpass("Inserisci Local Key CasaCesare: ")

print("\nConnessione al termostato...")
print("IP:", DEVICE_IP)
print("Protocollo:", VERSION)

try:
    dispositivo = tinytuya.Device(
        DEVICE_ID,
        DEVICE_IP,
        LOCAL_KEY
    )

    dispositivo.set_version(VERSION)
    dispositivo.set_socketTimeout(5)

    risposta = dispositivo.status()

    print("\n--- RISPOSTA TERMOSTATO ---")

    print(json.dumps(
        risposta,
        indent=4,
        ensure_ascii=False
    ))

    if isinstance(risposta, dict) and "dps" in risposta:

        print("\n--- VARIABILI DPS ---")

        for registro, valore in risposta["dps"].items():
            print(
                f"DPS {registro:>3} = "
                f"{str(valore):<15} "
                f"({type(valore).__name__})"
            )

    else:
        print("\nImpossibile leggere le variabili DPS.")

except Exception as errore:
    print("Errore:", errore)
