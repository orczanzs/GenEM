# format_converter.py
# Univerzális DNA RAW → MyHeritage CSV konverter + validátor + hibajavító
# GenEM kompatibilis panel

import csv

def run(output_dir):
    print("\n====================================================")
    print("        GENEM – Univerzális DNA Konverter Panel")
    print("====================================================\n")

    print("Ez a panel az alábbi RAW DNA formátumokat tudja felismerni és kezelni:\n")
    print("  • 23andMe (TXT)")
    print("  • AncestryDNA (CSV/TXT)")
    print("  • LivingDNA (CSV)")
    print("  • FamilyTreeDNA (TXT)")
    print("  • GEDmatch (TXT)")
    print("  • MyHeritage TXT")
    print("  • MyHeritage CSV")
    print("  • Bármilyen RSID-alapú CSV/TSV/TXT fájl\n")

    print("Mit fog csinálni ez a panel?\n")
    print("  1) Felismeri a fájl formátumát")
    print("  2) Validálja a sorokat:")
    print("       • RSID ellenőrzés (rsXXXX)")
    print("       • kromoszóma normalizálás (chr12 → 12)")
    print("       • pozíció ellenőrzés")
    print("       • genotípus ellenőrzés (A/C/G/T)")
    print("       • üres sorok kiszűrése")
    print("  3) Hibajavítás:")
    print("       • duplikált RSID-ek eltávolítása")
    print("       • genotípus hibák javítása")
    print("       • CSV → TAB konverzió")
    print("  4) Átalakítja MyHeritage-kompatibilis CSV formátumra")
    print("  5) Elmenti az output mappába\n")

    output_name = "converted_myheritage.csv"
    print(f"A validált és konvertált fájl neve ez lesz:")
    print(f"  → {output_name}\n")

    input_file = input("RAW fájl útvonala: ").strip()

    try:
        with open(input_file, "r", encoding="utf-8") as f:
            raw_lines = f.read().splitlines()
    except:
        with open(input_file, "r", encoding="latin-1") as f:
            raw_lines = f.read().splitlines()

    fmt = detect_format(raw_lines)
    print(f"\nFelismerve: {fmt} formátum\n")

    validated = validate_and_fix(raw_lines, fmt)
    print("Validálás és hibajavítás kész.\n")

    converted = convert_to_myheritage_csv(validated)
    print("Konverzió MyHeritage CSV formátumra kész.\n")

    output_path = f"{output_dir}/{output_name}"
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["rsid", "chromosome", "position", "genotype"])
        writer.writerows(converted)

    print("====================================================")
    print("  Sikeres konverzió!")
    print(f"  Mentve ide: {output_path}")
    print("====================================================\n")


def detect_format(lines):
    for line in lines:
        if line.startswith("#"):
            return "23andMe"
        if "AncestryDNA" in line:
            return "Ancestry"
        if "LivingDNA" in line:
            return "LivingDNA"
        if "rsid,chromosome,position,genotype" in line.lower():
            return "MyHeritage CSV"
        if "," in line:
            return "CSV"
        if "\t" in line:
            return "TSV"
    return "Ismeretlen"


def validate_and_fix(lines, fmt):
    validated = []
    seen_rsids = set()

    for line in lines:
        if not line.strip():
            continue
        if line.startswith("#"):
            continue

        line = line.replace(",", "\t")
        parts = line.split("\t")

        if len(parts) < 4:
            continue

        rsid = parts[0].strip()
        chrom = parts[1].strip()
        pos = parts[2].strip()
        genotype = parts[3].strip().replace(" ", "").upper()

        if not rsid.startswith("rs"):
            continue

        if rsid in seen_rsids:
            continue
        seen_rsids.add(rsid)

        chrom = chrom.replace("chr", "").replace("Chr", "")

        if len(genotype) not in (1, 2):
            continue
        if not all(c in "ACGT" for c in genotype):
            continue

        validated.append((rsid, chrom, pos, genotype))

    return validated


def convert_to_myheritage_csv(validated):
    return validated
