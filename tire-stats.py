#!/usr/bin/env python3

import sys
import math

# Lookup table for ETRTO reference rims (tire width -> rim width in mm)
REFERENCE_RIMS = {
    23: 15, 25: 15, 28: 17, 30: 17, 32: 19, 35: 19, 37: 19,
    40: 21, 42: 21, 47: 23, 50: 25, 54: 25, 57: 25, 60: 30,
    62: 30, 65: 30, 70: 35, 75: 35
}

def get_reference_rim(width):
    """Finds the closest reference rim for a given tire width."""
    # Finds the key (tire width) closest to the input
    closest_width = min(REFERENCE_RIMS.keys(), key=lambda k: abs(k - width))
    return REFERENCE_RIMS[closest_width]

def calculate_tire_specs(input_str):
    """
    Calculates tire specifications considering the actual rim width.
    Expected format: 'ETRTO' (e.g. '54-559') or 'ETRTO:RimWidth' (e.g. '54-559:30').
    """
    try:
        # Check if a specific rim width was provided (via ':')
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
        return None, f"Error in '{input_str}': Expected 'width-diameter' or 'width-diameter:rim'."

    # Get reference rim from lookup table
    reference_rim = get_reference_rim(nominal_width)

    # If no actual rim was specified, use the reference rim
    if actual_rim is None:
        actual_rim = reference_rim

    # Empirical approximation: h_new = B_nominal - k * (w_actual - w_reference)
    # k-factor = 0.4 (tire height decreases by 0.4 mm per 1 mm wider rim)
    k_factor = 0.4
    actual_height = nominal_width - k_factor * (actual_rim - reference_rim)

    # Calculate new values based on adjusted tire height
    diameter = rim_diameter + (2 * actual_height)
    radius = diameter / 2.0
    circumference = diameter * math.pi

    return {
        "input": input_str,
        "etrto": etrto,
        "actual_rim": actual_rim,
        "height": actual_height,
        "diameter": diameter,
        "radius": radius,
        "circumference": circumference
    }, None

def main():
    if len(sys.argv) < 2:
        print("Usage: ./tire-stats.py <ETRTO[:RimWidth]> ...")
        print("Examples:")
        print("  Standard (uses reference rim):    ./tire-stats.py 54-559")
        print("  With specific rim width:          ./tire-stats.py 54-559:30")
        print("  Multiple inputs mixed:            ./tire-stats.py 37-622 54-559:30 28-622:21")
        sys.exit(1)

    inputs = sys.argv[1:]
    first_specs = None
    reference_speed = 25.0  # km/h

    # Table header
    header = f"{'ETRTO':<15} | {'Height (mm)':<12} | {'Diameter (mm)':<14} | {'Circumference (mm)':<18} | {'Δ Diameter (mm)':<16} | {'Δ Circumference (mm)':<20} | {'Speed (km/h)':<12}"
    print(header)
    print("-" * len(header))

    # Calculate and display
    for item in inputs:
        specs, error = calculate_tire_specs(item)
        
        if error:
            print(f"{item:<12} | {error}")
        else:
            # Store the first specs as reference
            if first_specs is None:
                first_specs = specs
                delta_diameter = 0.0
                delta_circumference = 0.0
                actual_speed = reference_speed
            else:
                delta_diameter = specs['diameter'] - first_specs['diameter']
                delta_circumference = specs['circumference'] - first_specs['circumference']
                # Calculate actual speed based on circumference ratio
                # Same rotations/minute with different tire = different speed
                actual_speed = reference_speed * (specs['circumference'] / first_specs['circumference'])
            
            etrto_display = f"{specs['etrto']}:{specs['actual_rim']:.0f}"
            print(f"{etrto_display:<15} | {specs['height']:<12.2f} | {specs['diameter']:<14.2f} | "
                  f"{specs['circumference']:<18.2f} | {delta_diameter:<16.2f} | {delta_circumference:<20.2f} | {actual_speed:<12.2f}")

if __name__ == "__main__":
    main()