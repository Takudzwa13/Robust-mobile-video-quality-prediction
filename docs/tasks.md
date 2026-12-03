# Project Tasks

## Completed

- [x] Inspect the MONROE-AStream dataset
- [x] Inspect the streaming logs and network metadata
- [x] Correct the bitrate extraction
- [x] Process the usable streaming experiments
- [x] Match streaming records with network measurements
- [x] Prevent future-data leakage using past-only matching
- [x] Apply a maximum network-measurement age of 15 seconds
- [x] Create the final model-ready dataset
- [x] Split the dataset by complete experiments
- [x] Confirm zero experiment overlap between splits
- [x] Evaluate the most-common-bitrate baseline
- [x] Evaluate the current-bitrate baseline
- [x] Train and evaluate a Decision Tree
- [x] Train and evaluate a Random Forest
- [x] Train and evaluate CatBoost
- [x] Train and evaluate a TabM-inspired neural ensemble
- [x] Design and evaluate StreamContextNet
- [x] Complete the feature-group ablation experiments
- [x] Compare all five models on the final test set
- [x] Measure accuracy, Macro F1, within-one accuracy, MAE and RMSE
- [x] Measure model parameters and tree complexity
- [x] Measure CPU inference time
- [x] Create the final result tables and graphs
- [x] Update the model-comparison notebook
- [x] Update the README
- [x] Prepare the final presentation
- [x] Upload the final presentation to GitHub

## Remaining Documentation

- [ ] Complete the final written report
- [ ] Add the final report files to the repository
- [ ] Review the notebook for clear explanations and reproducibility
- [ ] Confirm that all required submission files are included

## Future Work

- [ ] Repeat neural-network training with several random seeds
- [ ] Test the models on additional streaming datasets
- [ ] Study performance when network features are missing
- [ ] Study performance under noisy or delayed measurements
- [ ] Integrate StreamContextNet into a live streaming controller
- [ ] Measure buffering, video quality and data usage
- [ ] Evaluate the effect on the viewer’s playback experience