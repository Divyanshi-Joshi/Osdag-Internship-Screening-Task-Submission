# Beam Analysis Report Generator

A Python script that generates professional engineering PDF reports for beam structural analysis with contour-style Shear Force and Bending Moment diagrams.

## 📋 Overview

This project provides an automated solution for creating comprehensive beam analysis reports. The script reads force distribution data from Excel files and produces publication-quality PDF reports using LaTeX and TikZ/pgfplots for vector graphics.

## Video Link : [CLICK HERE!](https://www.youtube.com/watch?v=u94NPnb5YYI)

## ✨ Features

- **Excel Data Integration**: Reads force data directly from Excel spreadsheets
- **Professional Reports**: Generates LaTeX-based PDF reports with proper formatting
- **Contour Diagrams**: Creates color-coded contour-style SFD and BMD plots
- **Vector Graphics**: All diagrams are scalable vector graphics (no pixelation)
- **Automated Workflow**: End-to-end report generation from data to PDF
- **Customizable**: Easy to modify templates and styling


## 🚀 Quick Start

### Prerequisites

- Python 3.7+
- LaTeX distribution (TeX Live, MiKTeX)
- Required Python packages (see requirements.txt)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/beam-analysis-report-generator.git
cd beam-analysis-report-generator
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure LaTeX is installed on your system

### Usage

#### Basic Usage
```bash
python generate_report.py
```

#### Custom Files
```bash
python generate_report.py --excel my_data.xlsx --image beam_config.png --output my_report
```

#### Command Line Options
- `--excel`: Path to Excel file containing force data (default: force_table.xlsx)
- `--image`: Path to beam configuration image (default: simply_supported_beam.png)
- `--output`: Output filename base (default: beam_analysis_report)

## 📁 Project Structure

```
beam-analysis-report-generator/
├── generate_report.py          # Main Python script
├── force_table.xlsx           # Sample force distribution data
├── simply_supported_beam.png  # Sample beam configuration image
├── requirements.txt           # Python dependencies
├── code_documentation.pdf     # Detailed code documentation
├── README.md                  # This file
└── PyLaTex report Screening task.docx  # Project requirements
```