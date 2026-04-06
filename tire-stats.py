#!/usr/bin/env python3

import sys
import math

# Lookup-Tabelle für ETRTO-Messfelgen (Reifenbreite -> Maulweite der Messfelge in mm)
REFERENCE_RIMS = {
    23: 15, 25: 15, 28: 17, 30: 17, 32: 19, 35: 19, 37: 19,
    40: 21, 42: 21, 47: 23, 50: 25, 54: 25, 57: 25, 60: 30,
    62: 30, 65: 30, 70: 35, 75: 35
}

def get_reference_rim(width):
    """Findet die passendste Messfelge für eine gegebene Reifenbreite."""
    # Sucht den Schlüssel (Reifenbreite), der der Eingabe am nächsten ist
    closest_width = min(REFERENCE_RIMS.keys(), key=lambda k: abs(k - width))
    return REFERENCE_RIMS[closest_width]

def calculate_tire_specs(input_str):
    """
    Berechnet die Reifenmaße unter Berücksichtigung der tatsächlichen Felgenbreite.
    Erwartetes Format: 'ETRTO' (z.B. '54-559') oder 'ETRTO:Felgenbreite' (z.B. '54-559:30').
    """
    try:
        # Prüfen, ob eine spezifische Felgenbreite übergeben wurde (durch ':')
        if ':' in input_str:
            etrto, actual_rim_str = input_str.split(':')
            actual_rim = float(actual_rim_str)
        else:
            etrto = input_str
            actual_rim = None

        width_str, rim_diameter_str = etrto.split('-')
        nominal_width = float(width_str)
        rim_diameter = float(rim_diameter_str)

    except ValueError:
        return None, f"Fehler bei '{input_str}': Erwartet 'Breite-Durchmesser' oder 'Breite-Durchmesser:Felge'."

    # Referenz-Messfelge aus der Lookup-Tabelle ermitteln
    reference_rim = get_reference_rim(nominal_width)

    # Wenn keine tatsächliche Felge angegeben wurde, nehmen wir die Messfelge an
    if actual_rim is None:
        actual_rim = reference_rim

    # Empirische Näherung: h_neu = B_nenn - k * (w_ist - w_nenn)
    # k-Faktor = 0.4 (pro 1 mm breiterer Felge sinkt die Reifenhöhe um 0.4 mm)
    k_factor = 0.4
    actual_height = nominal_width - k_factor * (actual_rim - reference_rim)

    # Berechnung der neuen Werte basierend auf der angepassten Reifenhöhe
    diameter = rim_diameter + (2 * actual_height)
    radius = diameter / 2.0
    circumference = diameter * math.pi

    return {
        "input": input_str,
        "etrto": etrto,
        "ref_rim": reference_rim,
        "act_rim": actual_rim,
        "height": actual_height,
        "diameter": diameter,
        "radius": radius,
        "circumference": circumference
    }, None

def main():
    if len(sys.argv) < 2:
        print("Verwendung: ./tire-specs.py <ETRTO[:Felgenbreite]> ...")
        print("Beispiele:")
        print("  Standard (nimmt Messfelge an):    ./tire-specs.py 54-559")
        print("  Mit spezifischer Felgenbreite:    ./tire-specs.py 54-559:30")
        print("  Mehrere Eingaben gemischt:        ./tire-specs.py 37-622 54-559:30 28-622:21")
        sys.exit(1)

    inputs = sys.argv[1:]

    # Tabellenkopf
    header = f"{'Eingabe':<14} | {'Ref-Felge':<9} | {'Ist-Felge':<9} | {'Höhe (mm)':<10} | {'Ø (mm)':<10} | {'Radius (mm)':<12} | {'Umfang (mm)':<12}"
    print(header)
    print("-" * len(header))

    # Berechnen und Ausgeben
    for item in inputs:
        specs, error = calculate_tire_specs(item)
        
        if error:
            print(f"{item:<14} | {error}")
        else:
            print(f"{specs['input']:<14} | {specs['ref_rim']:<9.1f} | {specs['act_rim']:<9.1f} | "
                  f"{specs['height']:<10.2f} | {specs['diameter']:<10.2f} | {specs['radius']:<12.2f} | {specs['circumference']:<12.2f}")

if __name__ == "__main__":
    main()