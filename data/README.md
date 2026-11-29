# Local Dataset Layouts

Do not commit the datasets. The `.gitignore` excludes files under `data/raw/` and `data/processed/` by default.

## NIH ChestX-ray14

Official source: [NIH Clinical Center ChestXray-NIHCC Box folder](https://nihcc.app.box.com/v/ChestXray-NIHCC). The project obtained `Data_Entry_2017_v2020.csv` (9,003,496 bytes) and only `images_001.tar.gz` (2,008,470,987 bytes). The archive passed its published MD5 checksum and extracted to 4,999 PNGs. The dataset is provided by NIH; cite Wang et al., *ChestX-ray8: Hospital-scale Chest X-ray Database and Benchmarks on Weakly-Supervised Classification and Localization of Common Thorax Diseases*, CVPR 2017, and acknowledge NIH Clinical Center. The remaining eleven image archives were not downloaded. This is a subset experiment and must not be described as full ChestX-ray14 evaluation.

For the current small subset, the extracted images are in `data/raw/chest_xray14/images/`; raw files remain ignored by Git. Patient ID is used for group-aware splitting.

Recommended layout:

```text
data/raw/chest_xray14/
  Data_Entry_2017.csv                 # or Data_Entry_2017_v2020.csv
  images/                              # images may also be nested below this folder
    *.png
```

The metadata needs `Image Index` and `Finding Labels`; if present, `Patient ID` is used for group-aware splitting. Otherwise the loader attempts the NIH `patient<number>` filename pattern. `No Finding` becomes an all-zero pathology vector. The dataset's source page requests attribution; retain the original metadata and cite the dataset paper in academic work.

## Kaggle APTOS retinopathy

To obtain the gated 2019 release, sign in to Kaggle, open the [APTOS 2019 data page](https://www.kaggle.com/competitions/aptos2019-blindness-detection/data), review and accept the competition rules in your own account, then download `train.csv` and `train_images.zip`. Extract the images into the layout below. The rules must be accepted by you; do not provide Kaggle credentials to the project or commit them. No APTOS files have been acquired.

```text
data/raw/aptos/
  train.csv                            # id_code, diagnosis
  train_images/
    <id_code>.png
```

The adapter reads the actual `diagnosis` values 0-4 described by the APTOS 2019 competition. The report does not identify a specific release, so confirm that your supplied files match this schema and the competition rules before training. No patient identifier is assumed.

## IDRiD retinopathy alternative (small release)

Because the APTOS competition download is about 10.22 GB and is not available locally, the project also supports the smaller IDRiD Disease Grading dataset for the same five-grade task. This is an alternative experiment and its results are not APTOS results. The original dataset paper describes 413 training and 103 testing fundus images with grades 0-4 under CC BY 4.0. The archive used here is the 212.4 MB `B. Disease Grading.zip` from a [Zenodo mirror record](https://zenodo.org/records/17219542) of the original [IEEE DataPort dataset](https://ieee-dataport.org/open-access/indian-diabetic-retinopathy-image-dataset-idrid). The archive checksum was verified (MD5 `b9239a4b956021a1cf0225522f11f58f`), all 516 images were readable, and no duplicate image hashes were found.

The archive's root folder can be extracted directly below `data/raw/idrid/`:

```text
data/raw/idrid/B. Disease Grading/
  1. Original Images/a. Training Set/IDRiD_*.jpg
  1. Original Images/b. Testing Set/IDRiD_*.jpg
  2. Groundtruths/a. IDRiD_Disease Grading_Training Labels.csv
  2. Groundtruths/b. IDRiD_Disease Grading_Testing Labels.csv
```

The loader reads `Image name` and `Retinopathy grade`. The same serial filenames are independently reused in train and test directories, so they are indexed within the official partition. Validation is stratified from the official training partition; the 103-image official test partition remains held out. The label tables do not document patient IDs, so patient-level independence cannot be verified. Run `python audit_data.py --task idrid_retinopathy --data-root data/raw/idrid` before training.

Observed counts across the full grading release: No DR 168, Mild NPDR 25, Moderate NPDR 168, Severe NPDR 93, and Proliferative DR 62. All 516 images were readable at 4288 x 2848; no missing image references or byte-identical duplicates were found.

## ISIC 2016 Challenge Task 3 (selected release)

```text
data/raw/isic2016/
  ISBI2016_ISIC_Part3_Training_Data.zip
  ISBI2016_ISIC_Part3_Training_GroundTruth.csv
  ISBI2016_ISIC_Part3_Test_Data.zip
  ISBI2016_ISIC_Part3_Test_GroundTruth.csv
  metadata.csv                         # generated from the four official files
  ISBI2016_ISIC_Part3_Training_Data/
  ISBI2016_ISIC_Part3_Test_Data/
```

The project selects Task 3 from the official 2016 ISBI challenge because it matches the report's skin-lesion classification scope, has small labeled train and test partitions, and is listed CC0. It labels lesions benign or malignant. Run `python prepare_isic2016.py` to safely extract the files, validate identifier coverage, create the explicit CC0 manifest, and create a readability/hash audit. The official test partition remains held out; validation is carved from the official training partition. The release does not supply patient/lesion IDs in its Task 3 label tables, so patient-level separation cannot be verified.

For any other ISIC release, use a separate manifest with `image_path`, `diagnosis`, `license`, and optional `patient_id`, `lesion_id`, and `split` columns. ISIC licenses vary by image, so preserve and check the exact license/attribution for the chosen collection.

The project does not automatically download datasets or accept third-party terms. Verify source access and licensing yourself before placing data here.

## Sample image folders

Genuine example images may be placed in the modality-specific folders below for local demonstration. They are kept local and are not committed to Git. Sample copies use generic filenames; the source dataset remains under `data/raw/`.

```text
data/samples/
  chest_xray14/
  aptos_retinopathy/
  idrid_retinopathy/
  isic_skin_lesion/
```

