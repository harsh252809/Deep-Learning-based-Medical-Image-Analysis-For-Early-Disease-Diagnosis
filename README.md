# Deep Learning Based Medical Image Analysis For Early Disease Detection

> Original college repository heading preserved from its initial commit: `# Deep-Learning-based-Medical-Image-Analysis-For-Early-Disease-Diagnosis`.


This repository implements a research prototype based on the supplied Phase-I project report. The report scopes three separate 2D image-analysis cases: thoracic findings in chest X-rays, diabetic-retinopathy grading in retinal fundus images, and skin-lesion classification in dermoscopic images. The application uses trained local checkpoints for predictions; it does not fabricate outputs when data or checkpoints are missing.

> **Academic research only.** The software is not clinically validated and does not diagnose disease. Model outputs must not replace a qualified clinician's assessment.

## Objectives

- Build transfer-learning image classifiers for the three modalities named in the report.
- Use dataset metadata and patient/lesion grouping to reduce split leakage where identifiers exist.
- Evaluate actual held-out predictions with accuracy, precision, recall, F1, sensitivity, specificity, ROC-AUC, and confusion matrices where the task supports them.
- Offer image upload, probability output, and optional Grad-CAM attention visualizations.
- Keep raw images, identifiers, and split manifests local by default; publish only sanitized audit/results artifacts and trained inference checkpoints for the completed experiments.

## Current implementation status

The supplied report is Phase I and contains objectives, literature review, scope, feasibility, and references. It does not prescribe split ratios, hyperparameters, or performance targets. The official ISIC 2016 Task 3 data have been evaluated with ResNet-18 on the untouched official test split. A second experiment uses only the first NIH ChestX-ray14 archive (4,999 of 112,120 images), patient-grouped split, and DenseNet-121. Since the full APTOS package is too large for the user's download preference, IDRiD is used as a small, explicitly labeled alternative for the same five-grade retinopathy task; its official 103-image test partition is retained. IDRiD is not APTOS, and its results must not be attributed to APTOS. NIH metrics are subset-only and show substantial false positives at threshold 0.5.

Read [`IMPLEMENTATION_CHECKLIST.md`](IMPLEMENTATION_CHECKLIST.md) for the requirement mapping and unresolved dataset inputs.

## Dataset sources and handling

The report names these sources:

| Research task | Source named in report | Adapter expectations |
|---|---|---|
| Thoracic disease classification | NIH ChestX-ray14 | Metadata CSV containing `Image Index` and `Finding Labels`; image files are searched recursively. Labels are parsed as multi-label findings. |
| Diabetic retinopathy grading | Kaggle APTOS Retinopathy | `train.csv` with `id_code` and `diagnosis`, plus labeled images. The adapter uses the five 0-4 severity grades described by the APTOS 2019 competition page. |
| Diabetic retinopathy small-data alternative | IDRiD Disease Grading | Official 413-image training and 103-image testing partitions; five 0-4 grades; CC BY 4.0. This is an explicitly disclosed substitute dataset, not APTOS. |
| Skin lesion classification | Official ISIC 2016 Challenge Task 3 | 900 training and 379 official test images; binary benign/malignant labels; CC0; four duplicate training copies removed. |

The selected ISIC files are from the [official ISIC Challenge data page](https://challenge.isic-archive.com/data/) and are listed as CC0. For NIH, the official label CSV and first image archive were obtained from the [NIH Clinical Center Box folder](https://nihcc.app.box.com/v/ChestXray-NIHCC); the other 11 archives were not downloaded. APTOS remains pending: its [Kaggle competition data](https://www.kaggle.com/competitions/aptos2019-blindness-detection/data) requires rule acceptance and a 10.22 GB download. The smaller IDRiD grading archive was obtained from a [Zenodo mirror](https://zenodo.org/records/17219542) of the [original IEEE DataPort release](https://ieee-dataport.org/open-access/indian-diabetic-retinopathy-image-dataset-idrid); the mirror retains CC BY 4.0 and identifies itself as a mirror rather than dataset creator. Cite the original dataset paper and verify source terms when redistributing.

See [`data/README.md`](data/README.md) for local layouts and audit commands. Raw datasets, local sample images, split manifests, and credentials are not committed. Inference checkpoints and sanitized evaluation artifacts for ISIC ResNet-18, NIH DenseNet-121, and IDRiD retinopathy are included so the app can run genuine predictions for each completed experiment.

## Methodology

The Phase-I report discusses CNNs, ResNet, DenseNet, and U-Net, and proposes transfer learning from pre-trained CNN models. This implementation makes ResNet-18, ResNet-50, and DenseNet-121 configurable classification backbones. A configured choice is an implementation option, not a claim that the report selected a winner. Thoracic labels use a multi-label sigmoid/BCE objective; APTOS, IDRiD, and manifest-defined ISIC labels use multiclass softmax/cross-entropy. Class weights are calculated from the training partition only. The model is selected by validation loss and the test partition is evaluated after training.

Where patient or lesion IDs are available, records are split as groups. APTOS and IDRiD do not have documented patient identifiers in the grading tables; IDRiD's official train/test partition is retained and validation is carved from its training set. This does not establish patient independence. The split manifest stores relative image names and hashed group IDs rather than absolute paths or raw group IDs.

Grad-CAM can be shown for supported classifiers. It is an attention visualization, **not a lesion segmentation mask** or a clinically validated explanation. U-Net is not included in the training path because the report does not specify a segmentation target or supply segmentation masks.

## Repository structure

```text
app.py                         Streamlit research application
audit_data.py                  Dataset readability, dimensions, duplicates, labels
prepare_isic2016.py            ISIC 2016 extraction, manifest and duplicate/leakage audit
train.py                       Task-specific training and held-out evaluation
config.py                      Paths and explicit reproducible defaults
src/
  data/                        ChestX-ray14, APTOS, IDRiD, ISIC adapters and split logic
  datasets.py                  PyTorch image dataset wrapper
  preprocessing.py             Shared validation and image transforms
  models.py                    ResNet/DenseNet transfer-learning registry
  training.py                  Validation-selected training and checkpointing
  evaluation.py                Classification metrics
  prediction.py                Checkpoint loading and image inference
  explainability.py            Optional Grad-CAM visualization
  pipeline.py                  End-to-end experiment orchestration
  visualizations.py            Results figures from actual experiment files
tests/                         Unit and mechanics-only integration tests
data/raw/                      Local datasets (ignored by Git)
models/saved_models/           ISIC ResNet-18, NIH DenseNet-121 and IDRiD ResNet-18 checkpoints tracked
reports/generated/             Sanitized audit and results for completed experiments
Phase_III_Project_Submission/  Academic reports and demonstration materials
```

## Requirements and setup

Use Python 3.11. The root `requirements.txt` selects CPU-only PyTorch/TorchVision for Streamlit Community Cloud and CPU-only local runs. For CUDA training, install a matching GPU PyTorch/TorchVision pair for your system after installing the requirements, following the [official PyTorch selector](https://pytorch.org/get-started/locally/).

The Phase III PDFs can be regenerated from the saved ISIC experiment artifacts with `python generate_phase3.py`. Install the optional PDF generator dependency with `python -m pip install -r requirements-docs.txt` first.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

ImageNet weights are requested by default and may download on the first training run. If network access is unavailable, provide cached weights or explicitly use `--no-pretrained`; that run is not transfer learning and must be labeled accordingly in any report.

## Audit, train, test

Place the local data according to [`data/README.md`](data/README.md), then audit it:

```bash
python audit_data.py --task chest_xray14 --hash-images
python audit_data.py --task aptos_retinopathy --hash-images
python audit_data.py --task idrid_retinopathy --data-root data/raw/idrid --hash-images
python audit_data.py --task isic_skin_lesion --data-root data/raw/isic2016 --manifest metadata.csv --hash-images
```

Hashing all images reads every file and can take time. Run one task at a time. The audit records image readability, dimension counts, class frequencies, missing references, and byte-identical duplicates.

Train a task/model after checking the audit report:

```bash
python train.py --task chest_xray14 --architecture densenet121
python train.py --task aptos_retinopathy --architecture resnet50
python train.py --task idrid_retinopathy --data-root data/raw/idrid --architecture resnet18 --epochs 12 --batch-size 8 --augment
python train.py --task isic_skin_lesion --data-root data/raw/isic2016 --manifest metadata.csv --architecture resnet18 --epochs 8 --batch-size 8 --augment
```

Use `--data-root` for a non-default location, `--manifest` for a custom ISIC manifest, and explicit `--epochs`, `--batch-size`, `--learning-rate`, and `--seed` values for reproducible runs. No dataset-specific experiment should be run until its actual classes, image counts, license metadata, and split coverage have been checked.

## Run the application

```bash
streamlit run app.py
```

The application offers overview, image analysis, dataset status, model results, and methodology screens. It previews valid uploads and only predicts when a real checkpoint exists for the selected task/backbone. The maximum accepted image size is 20 MB. Uploaded image bytes are kept in memory by the application code.

### Streamlit Community Cloud

Deployment instructions are in [`DEPLOYMENT.md`](DEPLOYMENT.md). The personal repository's `main` branch is the current source with `app.py` as the entrypoint and Python 3.11 selected in Community Cloud. The root `requirements.txt` installs CPU-only PyTorch. The app caches only the selected checkpoint. ISIC ResNet-18, NIH subset DenseNet-121, and IDRiD ResNet-18 checkpoints are available for inference; APTOS remains pending. Verify each workflow on the hosted app after the latest changes are pushed and Community Cloud rebuilds.

## Tests

```bash
python -m pytest
```

The tests include mechanics-only fixtures made from generated images for loading, preprocessing, output shape, checkpoint reload, metric calculations, grouped splits, and one-epoch training. They are not medical examples or performance evidence. After the IDRiD adapter test was added, the full suite passed 14 tests; bytecode compilation and `pip check` passed. Actual NIH subset and IDRiD audits, training, held-out evaluation, checkpoint-backed inference, and UI Grad-CAM were also executed. APTOS remains pending.

## Evaluation and interpretation

For multiclass tasks, the pipeline reports accuracy, macro precision/recall/F1, one-vs-rest ROC-AUC, per-class sensitivity/specificity, and a confusion matrix. For the multi-label chest task it reports subset accuracy, macro precision/recall/F1, per-label sensitivity/specificity/ROC-AUC, and per-label confusion matrices. ROC-AUC is `null` when the held-out set lacks either class for a label. Model comparison must use the same dataset release and split policy; published literature results are context, not this project's measured scores.

## Limitations and future work

- NIH ChestX-ray14 is represented by the first official archive only (4,999 of 112,120 images); this is a limited subset experiment. APTOS 2019 files are still unavailable because the full Kaggle package is about 10.22 GB and the competition rules require user-side acceptance.
- IDRiD is an explicitly disclosed small-data alternative for the five-grade retinopathy task. Its results are not APTOS results. The official test partition has 103 images, no patient IDs are included in the grade metadata, and its small class counts limit confidence.
- ISIC uses official 2016 Task 3 binary benign/malignant labels. The label files provide no patient identifiers, so patient-level separation cannot be verified; the official test split is preserved and byte-identical training copies are removed.
- ISIC, NIH subset, and IDRiD metrics, histories, plots, and inference checkpoints are included for app results. Raw medical images, local sample images, and split manifests remain ignored. APTOS training, live verification of the updated hosted app, and actual MOV recording remain pending.
- Grad-CAM is not a localization ground truth and does not establish causal explanation.
- Dataset shift, label noise, imbalance, and class-specific coverage can affect results. Clinical testing, governance, and regulatory review are outside this academic prototype.

ISIC, the explicitly limited NIH subset, and IDRiD are audited and trained. IDRiD is clearly identified as an alternative dataset; the APTOS-specific result remains pending. No diagnostic or clinical performance claim is made here.

## Measured ISIC 2016 results

Single ImageNet-pretrained ResNet-18 run, seed 42, 8 epochs. The official ISIC test partition (379 images; 304 benign, 75 malignant) was preserved for final evaluation and not used for checkpoint selection. The best checkpoint was selected by validation loss (0.6302).

| Metric | Test result |
|---|---:|
| Accuracy | 0.7810 |
| Macro precision | 0.6817 |
| Macro recall / sensitivity | 0.7279 |
| Macro F1 | 0.6965 |
| Macro ROC-AUC (one-vs-rest) | 0.8076 |
| Malignant precision / sensitivity / F1 | 0.4615 / 0.6400 / 0.5363 |

Only one backbone was trained, so there is no comparative winner. The malignant class has materially lower precision and F1; the output is experimental and not a clinical result.

## Measured NIH ChestX-ray14 subset results

The first official archive contains 4,999 readable 1024 × 1024 images. A deterministic 70/15/15 split was grouped by patient (3,499/750/750 images across 1,195/70/70 patient groups). DenseNet-121 trained for 8 epochs; validation loss selected epoch 3 (1.5056). The held-out test has 750 images from 70 patients. Outputs use sigmoid probabilities with a fixed 0.5 per-label threshold.

| Held-out metric | Result |
|---|---:|
| Macro ROC-AUC | 0.7070 |
| Macro F1 | 0.1734 |
| Macro precision | 0.1019 |
| Macro recall / sensitivity | 0.7290 |
| Exact-set accuracy | 0.0173 |

These are subset results, not full NIH ChestX-ray14 results. At threshold 0.5, recall is much higher than precision, so the model produces many false positives. It is for academic demonstration only.

## Measured IDRiD retinopathy alternative results

ImageNet-pretrained ResNet-18, seed 42. The official 413-image training partition was split into 339 training and 74 validation images; the official 103-image test partition remained held out. This is IDRiD, not APTOS.

| Metric | Official held-out test |
|---|---:|
| Accuracy | 0.3786 |
| Macro precision | 0.4597 |
| Macro recall | 0.4515 |
| Macro F1 | 0.3710 |
| Macro ROC-AUC (one-vs-rest) | 0.7829 |

The test set has only five Mild NPDR examples, so class-specific estimates are unstable. This experiment supports a research demonstration, not clinical use or generalization claims.

## Application screenshots

These are genuine captures from the earlier local ISIC-only app version. The current app additionally supports NIH subset and IDRiD model workflows, which were verified in the browser; the old dashboard screenshot's one-model count is historical.

![Application dashboard](Phase_III_Project_Submission/screenshots/dashboard.png)

![ISIC inference and class probabilities](Phase_III_Project_Submission/screenshots/analysis.png)

![Held-out model results page](Phase_III_Project_Submission/screenshots/model_results.png)

