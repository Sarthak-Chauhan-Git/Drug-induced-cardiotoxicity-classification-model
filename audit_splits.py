"""Audit molecular identity and scaffold overlap without training or reporting individual compounds."""
import argparse
from collections import Counter
import csv
from itertools import combinations
import json
from data_paths import resolve_dataset_paths


def summarize_smiles(stream, chemistry=False):
    reader = csv.DictReader(stream)
    columns = {key.strip().upper(): key for key in (reader.fieldnames or [])}
    if "SMILES" not in columns:
        raise ValueError("CSV requires a SMILES column")
    label_col = next((columns[key] for key in ("ACTIVITY", "LABEL", "CLASS", "TARGET", "Y")
                      if key in columns), None)
    if label_col is None:
        raise ValueError("CSV requires a label column")
    exact, canonical, scaffolds = set(), set(), set()
    labels = Counter()
    rows = blank = invalid_molecules = acyclic = 0
    if chemistry:
        from rdkit import Chem, rdBase
        from rdkit.Chem.Scaffolds import MurckoScaffold
    for row in reader:
        rows += 1
        label = (row.get(label_col) or "").strip()
        try:
            value = float(label)
        except ValueError:
            value = None
        labels[str(int(value)) if value in (0, 1) else "missing_or_other"] += 1
        smiles = (row.get(columns["SMILES"]) or "").strip()
        if not smiles:
            blank += 1
            continue
        exact.add(smiles)
        if chemistry:
            with rdBase.BlockLogs():
                mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                invalid_molecules += 1
                continue
            canonical.add(Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True))
            scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol)
            if scaffold:
                scaffolds.add(scaffold)
            else:
                acyclic += 1
    summary = {
        "rows": rows, "class_counts": dict(labels), "blank_smiles_rows": blank,
        "distinct_exact_smiles": len(exact), "duplicate_exact_smiles_rows": rows - blank - len(exact),
    }
    identities = {"exact": exact}
    if chemistry:
        summary.update({
            "invalid_smiles_rows": invalid_molecules, "no_murcko_scaffold_rows": acyclic,
            "distinct_canonical_molecules": len(canonical), "distinct_nonempty_scaffolds": len(scaffolds),
        })
        identities.update(canonical=canonical, scaffold=scaffolds)
    return summary, identities


def overlap_report(splits):
    """Combine only aggregate counts; raw structures never enter the output."""
    summaries = {name: result[0] for name, result in splits.items()}
    pairs = {}
    for a, b in combinations(splits, 2):
        first, second = splits[a][1], splits[b][1]
        pairs[f"{a}__{b}"] = {key: len(first[key] & second[key]) for key in first}
    return {"splits": summaries, "pairwise_distinct_overlap": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", help="Paper_data directory or its parent")
    parser.add_argument("--chemistry", action="store_true",
                        help="Also compare canonical isomeric SMILES and nonempty Bemis-Murcko scaffolds (RDKit)")
    args = parser.parse_args()
    files = resolve_dataset_paths(args.data_dir)
    splits = {}
    for name in ("SMILES_TRAIN", "SMILES_TEST1", "SMILES_TEST2", "SMILES_TEST3"):
        with files[name].open(encoding="utf-8-sig", newline="") as stream:
            splits[name] = summarize_smiles(stream, args.chemistry)
    print(json.dumps(overlap_report(splits), indent=2))


if __name__ == "__main__":
    main()
