# CADVision AI – AI-Assisted CAD Visual Inspection System

## Overview

CADVision AI is an AI-assisted visual inspection project designed to support the comparison of Computer-Aided Design (CAD) component references with real-world assembly images.

The system uses image processing, segmentation masks, and component metadata to visualize CAD components and support component-level inspection.

## Objectives

- Visualize individual components from CAD reference images.
- Map component information using JSON metadata and segmentation masks.
- Compare CAD references with real assembly images.
- Support component-level inspection and verification.
- Propose an architecture for component localization and dimensional deviation analysis.

## Key Features

- CAD component mapping using segmentation masks.
- JSON-based component metadata processing.
- Real assembly image visualization.
- Side-by-side CAD and real-image comparison.
- Interactive Streamlit inspection dashboard.
- Manual component verification.
- Inspection output and report generation.

## Technology Stack

- **Programming Language:** Python
- **Image Processing:** OpenCV
- **Data Processing:** NumPy, Pandas
- **Visualization:** Matplotlib, Plotly
- **Image Analysis:** Scikit-image, SciPy
- **Web Framework:** Streamlit

## Project Structure

```text
CADVision-AI/
│
├── app.py
├── requirements.txt
├── CADVision_AI_Output.pdf
│
├── src/
│   ├── inspection_engine.py
│   ├── dataset_loader.py
│   ├── inspect_mask.py
│   ├── check_registration.py
│   ├── component_match_test.py
│   └── fastener_diagnostic.py
│
├── dataset/
├── outputs/
├── architecture/
├── docs/
└── submission/
```

## Installation

Clone the repository:

```bash
git clone https://github.com/srishtishf3e5/CADVision-AI.git
cd CADVision-AI
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## Current Implementation

The current implementation includes CAD component mapping, segmentation-mask visualization, real-image comparison, and a manual component verification workflow.

Automated component presence/absence detection and dimensional verification have not yet been validated. These remain areas for further development.

## Proposed Future Enhancements

- Automated CAD-to-real-image registration.
- Component localization and matching.
- Automated component presence/absence detection.
- Position deviation measurement.
- Dimensional tolerance verification.
- Automated inspection reports with PASS, FAIL, and UNCERTAIN classifications.

## Project Output

The repository includes visual comparison results and CAD component maps generated during the inspection workflow.

Refer to `CADVision_AI_Output.pdf` for the visual output.

## Author

**Srishti Sharma**

GitHub: https://github.com/srishtishf3e5

---

*CADVision AI – Bridging CAD references and real-world visual inspection.*
