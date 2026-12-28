"""Resolve the eight inputs used by Cardiotoxicity.ipynb without absolute local paths."""
import os
from pathlib import Path

DATASET_HANDLE = "sarthakchauhanml/smiles-dataset-with-fingerprints-rdkit-images"
KAGGLE_ROOT = Path("/kaggle/input/datasets") / DATASET_HANDLE / "Paper_data"
FILES = {
    "SMILES_TRAIN": "labeled_data/train/train_validation_pipe1.csv",
    "SMILES_TEST1": "labeled_data/test/external_test_set_neg.csv",
    "SMILES_TEST2": "labeled_data/test/external_test_set_new.csv",
    "SMILES_TEST3": "labeled_data/test/external_test_set_pos.csv",
    "FP_TRAIN": "pipeline1_features/train/cardiotrainall_merged.csv",
    "FP_TEST1": "pipeline1_features/test/cardiotestnegall_merged.csv",
    "FP_TEST2": "pipeline1_features/test/cardiotestnewall_merged.csv",
    "FP_TEST3": "pipeline1_features/test/cardiotestposall_merged.csv",
}


def checked_paths(root):
    """Accept either Paper_data itself or its containing directory."""
    root = Path(root).expanduser()
    if (root / "Paper_data").is_dir():
        root = root / "Paper_data"
    result = {name: root / relative for name, relative in FILES.items()}
    missing = [FILES[name] for name, path in result.items() if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            f"Cardiotoxicity data incomplete at {root}; missing: {', '.join(missing)}"
        )
    return {name: path.resolve() for name, path in result.items()}


def resolve_dataset_paths(data_dir=None, allow_download=False):
    """Use an explicit path, local data, a Kaggle mount, or an opt-in download."""
    explicit = data_dir if data_dir is not None else os.environ.get("CARDIOTOX_DATA_DIR")
    if explicit:
        return checked_paths(explicit)
    local_root = Path("data/Paper_data")
    if local_root.is_dir():
        return checked_paths(local_root)
    if KAGGLE_ROOT.is_dir():
        return checked_paths(KAGGLE_ROOT)
    if allow_download:
        import kagglehub
        return checked_paths(kagglehub.dataset_download(DATASET_HANDLE))
    raise FileNotFoundError(
        "Set CARDIOTOX_DATA_DIR (a Paper_data directory or its parent), "
        "place it under data/Paper_data, or use a mounted Kaggle dataset."
    )
