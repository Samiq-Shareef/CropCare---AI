# CropCare AI

**AI-Based Crop Disease Detection and Crop Identification**

Python Programming and Applications — Course Project  
III Semester B.Tech. Robotics & AI, School of ECE  
REVA University

## Team

| Name | SRN | GitHub username |
|---|---|---|
| Leela Prasad K.R. | R25EV019 | [leelaprasadkr](https://github.com/leelaprasadkr) |
| Nisha Amashi | R25EV030 | [Nisha-Amashi](https://github.com/Nisha-Amashi) |
| Shayan Shareef | R25EV048 | [Shayanshareef-dev](https://github.com/Shayanshareef-dev) |
| Shreyas R Kamath | R25EV050 | [Shreyaskamath1921](https://github.com/Shreyaskamath1921) |

## What this project does

CropCare AI is a machine-learning-based application intended to help users identify crop leaves and recognise possible diseases from leaf images. The user provides an image through the application, and the trained image-classification model analyses it and displays a predicted class. The repository includes a Streamlit interface, TensorFlow/Keras model files, and class-name data used by the application. The project is intended as a student prototype and its predictions should be treated as decision-support information, not as a substitute for confirmation by an agricultural expert.

## Main features

- Upload a crop-leaf image through a Streamlit web interface.
- Use a trained TensorFlow/Keras model to classify supported leaf categories.
- Display the predicted class through the application.
- Keep model files and their class-name mapping in the repository.
- Review recent analyses in the session history and explore them in the analytics panel.
- Filter activity by predicted crop and label source, then download the filtered data as CSV.

## Technologies used

- **Python** — application logic.
- **Streamlit** — interactive web interface.
- **TensorFlow / Keras** — loading and running trained classification models.
- **NumPy** — numerical operations and mean model confidence.
- **Pandas** — analytics tables, filters, grouped counts and CSV export.
- **Pillow** — image handling.
- **Matplotlib** — crop activity chart grouped by label source.
- **Scikit-learn** — machine-learning utilities.

## Datasets and data sources

CropCare AI uses publicly available plant-leaf image datasets as data sources for model development and evaluation. The links below point to the original dataset repositories and distribution pages.

### 1. PlantVillage

- **GitHub repository:** https://github.com/spMohanty/PlantVillage-Dataset
- **Hugging Face dataset:** https://huggingface.co/datasets/mohanty/PlantVillage
- Contains labelled images of healthy and diseased plant leaves. The repository documents colour, grayscale and segmented image versions.

### 2. PlantDoc

- **Cropped-PlantDoc classification dataset:** https://github.com/pratikkayal/PlantDoc-Dataset
- **PlantDoc object-detection dataset:** https://github.com/pratikkayal/PlantDoc-Object-Detection-Dataset
- The PlantDoc paper repository describes 2,598 images across 13 plant species and up to 17 disease classes. The object-detection dataset is provided separately.

**Dataset note:** These are external dataset sources; the full datasets are not stored in this GitHub repository. Refer to each source's README and licence before downloading, redistributing or using its data. Dataset class names and splits should be checked against the labels and preprocessing used by the CropCare AI models.

## Repository structure

```text
CropCare---AI/
├── main.py                   # M1 Unit 1 console program
├── app_redesigned.py
├── app.py                    # Main bilingual English/Kannada Streamlit application
├── app_redesigned23.py       # Previous redesigned version
├── history_analytics.py       # Session data, filters and summaries
├── history_charts.py          # Matplotlib chart
├── history_dashboard.py       # Streamlit analytics controls
├── tests/                     # Analytics and Streamlit checks
├── requirements.txt
├── run_cropcare.bat          # Windows launcher (expects a local venv/)
├── models/
│   ├── best_cropcare_model.keras
│   ├── class_names.json
│   └── crop_validator.keras
├── expanded_training_output/
│   ├── class_names.json
│   └── cropcare_33class.keras
├── expanded_training_output_v2/
│   ├── class_names.json
│   └── cropcare_33class_best.keras
├── .devcontainer/
└── .gitignore
```

The repository also contains additional development and training assets. The folder listing above highlights the main application, dependency file and model locations.

## How to run it

### 1. Clone the repository

```bash
git clone https://github.com/leelaprasadkr/CropCare---AI.git
cd CropCare---AI
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```bat
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

TensorFlow installation can depend on your operating system, Python version and hardware. Use a TensorFlow-supported Python environment if installation fails.

### 4. Run the M1 console program

The M1 program is a separate Python console milestone. It records crop-health observations and provides simple rule-based risk guidance using only Unit 1 constructs.

```bash
python main.py
```

### 5. Start the Streamlit application

Run the latest bilingual English/Kannada application:

```bash
streamlit run app.py
```

The language selector is in the sidebar. The app loads the 33-class disease model and class labels from `expanded_training_output_v2/`, and the crop-image validator from `models/`. The optional hero photograph at `assets/hero.jpg` is not required; the app generates its own illustration when that file is absent.

### 6. Run in GitHub Codespaces

Open the repository in Codespaces. The development container installs the dependencies and starts the bilingual app on port 8501.

### 7. Deploy on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
2. Choose **Create app** → **Yup, I have an app**.
3. Select repository `leelaprasadkr/CropCare---AI`, branch `main`, and entrypoint `app.py`.
4. In **Advanced settings**, select Python **3.12**, then deploy.
5. After the first deployment, future commits to `main` are automatically redeployed by Community Cloud.

Streamlit will print a local URL (usually `http://localhost:8501`) to open in your browser.

**Windows launcher:** after creating the local `venv` and installing the dependencies into it, you can also double-click `run_cropcare.bat`. The batch file specifically looks for `venv\Scripts\python.exe` and starts the bilingual `app.py`.

## Explore session analytics

1. Upload a supported leaf photograph and run an analysis.
2. Select **Analytics** in the sidebar or scroll past **Prediction history**.
3. Filter by **Predicted crop** or **Label source**. The crop comes from the model prediction. A manually selected demo label is counted separately from an AI label.
4. Check **Mean AI confidence** and its sample count. This is an average of valid scores from model-labelled records, not a measurement of correctness or disease severity.
5. Open **View chart data** to read the plotted counts in a table. Select **Download filtered CSV** to save the displayed subset. The export includes analysis metadata and omits thumbnails and uploaded images.

The analytics panel reads the current Streamlit session. Use **Clear History** to reset the existing timeline and analytics together. The new controls and explanations follow the language selector. Chart legends and model data labels are in English.

### Screenshots

The screenshots show the running app after two analyses of a synthetic test image: one model label and one manual demo selection. The scores illustrate the interface and do not measure model accuracy.

![English session analytics with filters, metrics, a stacked chart and CSV download](docs/screenshots/session-analytics.png)

[View the Kannada interface](docs/screenshots/session-analytics-kannada.png)

## Run the checks

From the repository root with the virtual environment active:

```bash
python -m unittest discover -s tests -v
```

The tests cover aggregation, filtered totals, unknown and empty records, confidence handling, chart counts, and Streamlit state changes. See [release preparation](docs/release-checklist.md) for the checks that must be rerun after the M3 branches are integrated.

## Models and class labels

The `models/` directory contains the main application model, a crop validator and the corresponding class-name JSON file. The expanded training-output directories contain additional model artefacts and class-name data. Use the model and class mapping expected by the application code; the labels in a JSON file must match the output order of its associated model.

## Project milestones

- [x] **M0 — Repository setup:** project repository and initial application assets are present.
- [x] **M1 — Working console program:** `main.py` records crop-health observations, applies transparent rule-based risk guidance, stores entries in a list of dictionaries, and prints a formatted report. It uses only Unit 1 constructs and contains no functions, classes or imports.
- [x] **README team table:** names, SRNs and GitHub usernames added; verify all handles with the team before submission.
- [ ] **M3 — Reliability and persistent records:** validate and review the separate validation and persistence pull requests.
- [ ] **M4 — Analytics and handoff:** review the analytics pull request, rerun integrated checks after M3, and prepare the release.
- [ ] **Team contribution:** every group member must make at least one meaningful commit under their own GitHub account.
- [ ] **Submission check:** push all required files and verify that the repository is visible on GitHub.

## Course assignment note

The course assignment asks the **group repository** to contain the team charter, project description and milestone checklist in this README, along with the M1 console program as `main.py`. The M1 program is a separate course deliverable; the Streamlit application in this repository does not by itself replace that required console program. The console program gives rule-based field-observation guidance only; it does not load or execute the CropCare AI image-classification model.

## Disclaimer

CropCare AI is an academic prototype. Model predictions may be incorrect, especially for images, crops or disease classes not represented in the training data. Confirm important crop-health decisions with a qualified agricultural professional.

---

**Project:** CropCare AI  
**Course:** Python Programming and Applications  
**Institution:** REVA University, School of ECE
