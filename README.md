# Drug-induced cardiotoxicity classification

A research notebook exploring hERG channel-blocker classification from SMILES strings and precomputed molecular descriptors. It compares classical models with multimodal deep learning, including cross-attention between the molecular representations.

## Reproduce the notebook

Clone the repository and run from its root using Python 3.12 (the historical notebook was exported from 3.12.12).

```bash
python -m venv .venv
# Activate .venv using your shell's activation command.
python -m pip install -r requirements.txt
jupyter notebook Cardiotoxicity.ipynb
```

The requirements list the direct dependencies used by the notebook; they are not a fully verified historical environment lock. CPU execution is supported by the device selection code, but the experiments can be slow. For GPU execution, install a compatible PyTorch build using the [official instructions](https://pytorch.org/get-started/locally/).

## Data

The notebook references the Kaggle dataset [SMILES dataset with fingerprints and RDKit images](https://www.kaggle.com/datasets/sarthakchauhanml/smiles-dataset-with-fingerprints-rdkit-images). Its exported metadata identifies dataset ID 9474986 and source version ID 14906946. The data content, license, original source citations, and availability were not independently verified. Check permissions and record the exact downloaded version/hash before use or redistribution. No dataset is vendored in this repository.

The notebook expects eight files under `Paper_data/`: one training/validation SMILES CSV, three separately named external SMILES test CSVs (negative, new and positive), and their four paired descriptor CSVs. See `data_paths.py` for the exact paths. Use any of these:

- Set `CARDIOTOX_DATA_DIR` to your local `Paper_data` directory or its parent before running the notebook.
- Place the files under `data/Paper_data` in the checkout.
- Use the original mounted Kaggle dataset or, after reviewing its terms, run the notebook's single KaggleHub download fallback.

The path resolver checks that all required files are present. For Colab, clone the repository and start from the checkout directory so the helper module is available.

## Evaluation and limitations

The historical notebook uses a row-stratified validation split and cross-validation, plus three externally named test files. Their names alone do not establish external validity or molecular independence. A fresh evaluation should:

- Audit duplicates and cross-split molecular identity/scaffold overlap. For an exact-string check, run:
  ```bash
  python audit_splits.py --data-dir path/to/Paper_data
  ```
  For canonical isomeric SMILES and nonempty Bemis–Murcko scaffolds using RDKit:
  ```bash
  python -m pip install rdkit
  python audit_splits.py --data-dir path/to/Paper_data --chemistry
  ```
  The script reports aggregate overlap and invalid/acyclic counts; it does not standardize salts, tautomers or stereoisomers, prove absence of chemically related compounds, or perform training. Empty scaffolds are reported separately. Run the script on a reviewed local dataset; it does not download data.
- Verify one-to-one alignment between SMILES and descriptors, check label validity and class support. The historical loader truncates row-aligned imports to the shorter file and may map invalid labels to zero; these assumptions require audit.
- Split train/validation folds by molecular group where feasible, fit vocabulary and feature selection/scaling within each training fold, and retain untouched external groups. Present CV and validation scores as provisional until this is done.
- Fix thresholds on training/validation data before applying them to external tests. The historical notebook also computes dataset-specific optimal test thresholds; those metrics are retrospective diagnostics, not independent holdout performance. Report suitable metrics, class support and uncertainty without selecting thresholds using test labels.

No fresh real-data training, external validation, or numerical result is asserted by this update. The historical experiment is preserved; the portability changes do not change its model or reported results. This is educational research, not a substitute for clinical or regulatory safety assessments.

## Tests

Synthetic tests exercise local input resolution, exact identity overlap and, when RDKit is installed, canonical/scaffold equivalence.

```bash
python -m unittest discover -s tests -v
```

Code license: [Apache-2.0](LICENSE). Third-party data retains its own terms.
