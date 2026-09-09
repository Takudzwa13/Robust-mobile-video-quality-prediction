# Robust Mobile Video Quality Prediction

## Project Overview

This capstone project will develop a machine-learning model that predicts whether mobile video-streaming quality will be poor, moderate, or good.

The model will combine mobile-network measurements with simple visual-content features extracted from video segments.

## Research Question

Can visual-content complexity improve mobile video-quality prediction when network measurements are changing, missing, noisy, or delayed?

## Dataset

The project will use the public MONROE-AStream dataset.

The dataset contains:

- Mobile signal measurements such as RSRP, RSRQ and RSSI
- Video segment filenames and timestamps
- Segment bitrate, size and download time
- Buffer level and buffering events
- Video resolution and frame rate
- Network and experiment metadata

The initial dataset experiments used the Big Buck Bunny DASH video divided into two-second segments.

## Project Tasks

1. Download and inspect sample MONROE-AStream experiments.
2. Clean and organize the network and video-streaming data.
3. Extract visual-complexity features using OpenCV.
4. Match visual features with corresponding network measurements.
5. Create video-quality labels.
6. Train baseline machine-learning models.
7. Compare models with and without visual features.
8. Test the models with missing, noisy or delayed inputs.
9. Analyze the results and prepare the final report.

## First Three Weeks

### Week 1

- Create the GitHub repository
- Create the project structure
- Review the dataset documentation
- Confirm that video segments can be matched with network records

### Week 2

- Download sample MONROE-AStream files
- Inspect JSON, CSV and log files
- Identify useful columns
- Document missing values and data limitations

### Week 3

- Create the first data-inspection notebook
- Clean a small sample of the dataset
- Produce initial graphs
- Prepare a three-week progress summary

## Proposed Tools

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- OpenCV
- Scikit-learn
- XGBoost
- PyTorch
- Kaggle Notebooks
- GitHub and Visual Studio Code

## Repository Structure

```text
data/          Local raw and processed data
docs/          Project plans and documentation
notebooks/     Data analysis and model notebooks
reports/       Figures and progress reports
src/           Reusable Python source code