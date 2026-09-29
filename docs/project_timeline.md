# Project Timeline

## Project Title

Learning Robust Wireless and Telecommunication Representations from Multimodal Signals

## Week 1: Dataset Exploration

Status: Completed

- Organised the MONROE-AStream dataset
- Inspected experiment archives and runtime logs
- Inspected the cellular network metadata
- Identified useful streaming and network measurements
- Built a sample multimodal dataset

Main result:

A sample video experiment was successfully connected with nearby network measurements.

## Week 2: Full Dataset Preparation

Status: Completed

- Scanned 312 experiment summaries
- Identified Basic, SARA and Netflix experiments
- Inspected the ASTREAM JSON files
- Found and corrected the bitrate extraction error
- Processed 311 usable experiments
- Extracted 30,114 video segments
- Identified 20 actual bitrate levels

Main result:

The corrected streaming dataset contains the bitrate selected for each segment.

## Week 3: Network Matching and Model-Ready Data

Status: Completed

- Matched segments using the same node and interface
- Selected the nearest network timestamp
- Applied a maximum matching gap of 15 seconds
- Matched 26,005 segments
- Achieved an 86.36% network matching rate
- Attached network measurements to streaming segments
- Completed the data-quality checks
- Created 25,590 model-ready prediction rows

Main result:

The multimodal dataset became ready for machine-learning experiments.

## Week 4: Baselines and Initial Model

Status: Completed

- Split the data by experiment
- Created training and testing datasets
- Evaluated the most-common-bitrate baseline
- Evaluated the current-bitrate baseline
- Trained a Decision Tree classifier
- Evaluated exact accuracy and Macro F1
- Calculated MAE and RMSE
- Generated feature-importance results
- Compared streaming-only, network-only and combined features

Main results:

- Decision Tree exact accuracy: 73.07%
- Decision Tree Macro F1: 67.95%
- Within-one-level accuracy: 86.73%
- Current-bitrate baseline accuracy: 28.27%
- Streaming-only accuracy: 72.57%
- Network-only accuracy: 15.65%
- Combined-feature accuracy: 73.35%

## Week 5: Robustness Testing

Status: Next step

Planned tasks:

- Test performance separately for Basic, SARA and Netflix
- Test performance across network operators
- Test performance across nodes
- Study the effect of missing network measurements
- Study the effect of weak or noisy signal measurements
- Confirm that the results are stable across different train-test splits

## Week 6: Model Comparison

Status: Pending

- Train a Random Forest model
- Train a Gradient Boosting model
- Compare all models with the baselines
- Compare accuracy, Macro F1, MAE and RMSE
- Select the most reliable model

## Week 7: Final Analysis

Status: Pending

- Analyse common prediction errors
- Create a confusion matrix
- Compare performance across bitrate levels
- Create final graphs and tables
- Write the main findings and limitations

## Week 8: Final Documentation

Status: Pending

- Clean and explain the source code
- Update the README
- Complete the final report
- Prepare the final presentation
- Confirm that the GitHub repository is reproducible