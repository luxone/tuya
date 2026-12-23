#!/usr/bin/env python3

import tinytuya
import time
import getpass
import math

# ==================================================
# CONFIGURAZIONE
# ==================================================

DEVICE_NAME = "CasaCesare"
DEVICE_ID = "80160345483fda713c07"
DEVICE_IP = "192.168.1.23"
VERSION = 3.3

TIMEOUT = 5
TIMEOUT_FEEDBACK = 10

# Limiti software prudenziali, modificabili
TEMP_MIN = 5.0
TEMP_MAX = 30.0

LOCAL_KEY = getpass.getpass("Local Key: ")

# ==================================================
# CONNESSIONE
# ==================================================

device = tinytuya.Device(
    DEVICE_ID,
    DEVICE_IP,
    LOCAL_KEY
)

device.set_version(VERSION)
device.set_socketTimeout(TIMEOUT)
device.set_socketRetryLimit(1)

# ==================================================
# LETTURA REGISTRI
# ==================================================

def leggi_stato():

    try:
        risposta = device.status()

        if not isinstance(risposta, dict):
            print("Risposta non valida")
            return None

        if "Error" in risposta:
            print("Errore Tuya:", risposta["Error"])
            return None

        dps = risposta.get("dps")

        if not isinstance(dps, dict):
            print("Registri DPS non disponibili")
            return None

        return dps

    except Exception as errore:
        print("Errore comunicazione:", errore)
        return None


# ==================================================
# CONVERSIONE TEMPERATURE
# ==================================================

def temperatura(valore):

    if type(valore) in (int, float):
        return f"{valore / 2:.1f} °C"

    return "N/D"


def stato_bool(valore, attivo, inattivo):

    if valore is True:
        return attivo

    if valore is False:
        return inattivo

    return "N/D"


# ==================================================
# VISUALIZZAZIONE
# ==================================================

def visualizza_stato():

    dps = leggi_stato()

    if dps is None:
        print("\nTERMOSTATO NON RAGGIUNGIBILE")
        return

    modalita = {
        "0": "AUTOMATICO",
        "1": "MANUALE"
    }

    print("\n" + "=" * 48)
    print("       MASSIMALUCE - TERMOSTATO")
    print("=" * 48)

    print("Nome                 :", DEVICE_NAME)
    print("Indirizzo IP         :", DEVICE_IP)
    print("Comunicazione        : ONLINE")

    print("-" * 48)

    print("Stato                :",
          stato_bool(dps.get("1"), "ACCESO", "SPENTO"))

    print("Temperatura ambiente :",
          temperatura(dps.get("3")))

    print("Temperatura impostata:",
          temperatura(dps.get("2")))

    print("Modalità             :",
          modalita.get(dps.get("4"), "N/D"))

    print("Risparmio energetico :",
          stato_bool(dps.get("5"), "ATTIVO", "DISATTIVO"))

    print("Blocco tastiera      :",
          stato_bool(dps.get("6"), "ATTIVO", "DISATTIVO"))

    if (
        type(dps.get("2")) is int
        and type(dps.get("3")) is int
        and type(dps.get("1")) is bool
    ):

        richiesta = (
            dps["1"]
            and dps["2"] > dps["3"]
        )

        print("Richiesta teorica    :",
              "SI" if richiesta else "NO")

    print("Feedback relè        : NON DISPONIBILE")

    print("-" * 48)

    print("DPS 102              :", dps.get("102"))
    print("DPS 103              :", dps.get("103"))
    print("DPS 104              :", dps.get("104"))

    print("=" * 48)


# ==================================================
# SCRITTURA CON VERIFICA FEEDBACK
# ==================================================

def scrivi_dps(registro, valore):

    print(f"\nComando DPS {registro} = {valore}")

    try:
        risposta = device.set_value(registro, valore)

        if isinstance(risposta, dict) and "Error" in risposta:
            print("Errore scrittura:", risposta["Error"])
            print("Verifico comunque lo stato effettivo.")

    except Exception as errore:
        print("Errore invio:", errore)
        print("Verifico comunque lo stato effettivo.")

    inizio = time.monotonic()

    while time.monotonic() - inizio < TIMEOUT_FEEDBACK:

        time.sleep(0.5)

        dps = leggi_stato()

        if dps is None:
            continue

        feedback = dps.get(str(registro))

        if (
            type(feedback) is type(valore)
            and feedback == valore
        ):
            print("FEEDBACK CONFERMATO")
            return True

    print("FEEDBACK NON CONFERMATO")
    print("Verificare lo stato del termostato.")

    return False


# ==================================================
# IMPOSTAZIONE TEMPERATURA
# ==================================================

def imposta_temperatura():

    dps = leggi_stato()

    if dps is None:
        return

    if dps.get("4") != "1":
        print("Selezionare prima la modalità manuale.")
        return

    if dps.get("5") is not False:
        print("Disattivare prima la modalità ECO.")
        return

    try:
        valore = float(
            input("Temperatura desiderata °C: ").replace(",", ".")
        )

        if not math.isfinite(valore):
            print("Valore non valido")
            return

        if not TEMP_MIN <= valore <= TEMP_MAX:
            print(f"Limiti software: {TEMP_MIN} - {TEMP_MAX} °C")
            return

        if not (valore * 2).is_integer():
            print("Sono ammessi incrementi di 0,5 °C")
            return

        conferma = input(
            f"Confermi {valore:.1f} °C? [s/N]: "
        )

        if conferma.lower() == "s":
            scrivi_dps(2, int(valore * 2))

    except ValueError:
        print("Temperatura non valida")


# ==================================================
# COMANDI
# ==================================================

comandi = {
    "1": (1, True,  "Accensione"),
    "2": (1, False, "Spegnimento"),
    "4": (4, "1",   "Modalità manuale"),
    "5": (4, "0",   "Modalità automatica"),
    "6": (5, True,  "Attivazione ECO"),
    "7": (5, False, "Disattivazione ECO"),
    "8": (6, True,  "Blocco tastiera"),
    "9": (6, False, "Sblocco tastiera")
}


# ==================================================
# PROGRAMMA PRINCIPALE
# ==================================================

def main():

    while True:

        visualizza_stato()

        print("""
  1 - Accendi
  2 - Spegni
  3 - Imposta temperatura

  4 - Modalità manuale
  5 - Modalità automatica

  6 - Attiva ECO
  7 - Disattiva ECO

  8 - Blocca tastiera
  9 - Sblocca tastiera

  R - Aggiorna lettura
  0 - Esci
""")

        scelta = input("Selezione: ").strip().lower()

        if scelta == "0":
            break

        if scelta == "r":
            continue

        if scelta == "3":
            imposta_temperatura()

        elif scelta in comandi:

            registro, valore, descrizione = comandi[scelta]

            conferma = input(
                f"Confermi {descrizione}? [s/N]: "
            )

            if conferma.lower() == "s":
                scrivi_dps(registro, valore)

        else:
            print("Comando non valido")

        time.sleep(1)


if __name__ == "__main__":

    try:
        main()

    except (KeyboardInterrupt, EOFError):
        print("\nChiusura programma")

    finally:
        device.close()
