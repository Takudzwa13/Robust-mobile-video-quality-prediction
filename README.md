# Robust Mobile Video Quality Prediction

## About the project

This is my capstone project on mobile video streaming. My goal was to see whether machine-learning models could predict the bitrate that a streaming system would choose for the next video segment.

I used the MONROE-MMSys2018 AStream dataset. It contains information about video downloads, bitrate choices, mobile-network conditions and signal strength.

One important part of the project was matching each video segment with a network measurement. I only used network information recorded before the segment download. This helped me avoid using future information that would not be available in a real prediction situation.

## Main question

How well can a machine-learning model predict the next recorded video bitrate using the current streaming and mobile-network conditions?

## Preparing the data

After cleaning and matching the data, my final dataset contained:

- 23,010 video-segment records
- 299 separate streaming experiments
- 20 bitrate levels
- No missing values in the features used by the models

I separated the data by experiment. This means that records from the same experiment could not appear in both training and testing.

| Data split | Rows | Experiments |
|---|---:|---:|
| Training | 14,935 | 191 |
| Validation | 3,612 | 48 |
| Testing | 4,463 | 60 |

I allowed a network measurement to be up to 15 seconds old. No future network measurements were used.

## Features used

The models used information from two main groups.

The streaming information included:

- Current bitrate
- Segment number
- Segment size
- Download time
- Measured throughput
- Streaming algorithm

The network and context information included:

- Age of the network measurement
- Network frequency and band
- RSRP, RSRQ and RSSI
- Device, interface and network operator

## Models tested

I compared five models:

1. Decision Tree
2. Random Forest
3. CatBoost
4. A TabM-inspired neural ensemble
5. StreamContextNet

StreamContextNet is the network I developed for this project. It has one branch for streaming information and another branch for network and context information. The outputs from both branches are joined before the network predicts the next bitrate level.

## Final results

The table below shows the results on the test set.

| Model | Accuracy (%) | Macro F1 (%) | Within one level (%) | MAE (kbps) | RMSE (kbps) |
|---|---:|---:|---:|---:|---:|
| CatBoost | 77.12 | 69.68 | 88.03 | 282.39 | 998.18 |
| StreamContextNet | 76.16 | 68.14 | 88.28 | 281.70 | 995.05 |
| Random Forest | 75.94 | 62.21 | 87.14 | 285.65 | 992.19 |
| Decision Tree | 73.56 | 65.99 | 85.77 | 298.85 | 1020.36 |
| TabM-inspired neural ensemble | 72.17 | 64.83 | 88.10 | 289.97 | 1007.45 |

CatBoost had the highest exact accuracy at 77.12%. My StreamContextNet model was close, with an accuracy of 76.16%.

StreamContextNet also had the highest result for predictions within one neighboring bitrate level. This means that even when it did not predict the exact bitrate, its prediction was often close to the correct one.

## Model size

I also compared the size and complexity of the models.

| Model | Size or complexity |
|---|---|
| Decision Tree | 1 tree with 2,653 nodes |
| Random Forest | 200 trees with 374,190 total nodes |
| CatBoost | 531 trees with 132,337 total leaves |
| TabM-inspired neural ensemble | 17,504 trainable parameters |
| StreamContextNet | 6,340 trainable parameters |

StreamContextNet has about 63.8% fewer trainable parameters than the earlier neural ensemble. Even with fewer parameters, it produced better test accuracy.

## Prediction speed

I measured how long each model took to make predictions on all 4,463 test rows.

For this comparison, the input data was already prepared. The models ran on a CPU using one prediction worker and batches of up to 512 rows.

| Model | Time for the full test set (ms) | Average time per row (ms) |
|---|---:|---:|
| StreamContextNet | 3.27 | 0.00073 |
| Decision Tree | 4.97 | 0.00111 |
| Neural ensemble | 25.21 | 0.00565 |
| CatBoost | 111.08 | 0.02489 |
| Random Forest | 428.98 | 0.09612 |

StreamContextNet was the fastest model for predicting the full test set in this experiment. These times may be different on another computer or with different batch settings.

## How I evaluated the models

I used several measurements because accuracy alone does not explain everything:

- **Accuracy:** how often the exact bitrate was predicted
- **Macro F1:** how well the model performed across all bitrate classes
- **Within one level:** how often the prediction was correct or one bitrate level away
- **MAE:** the average bitrate error in kbps
- **RMSE:** a measurement that gives more weight to large errors
- **Inference time:** how long the model took to make predictions
- **Model size:** the number of parameters, trees, nodes or leaves

## What the results mean

The results show that the current streaming and network conditions contain useful information for predicting the next recorded bitrate.

CatBoost gave the best exact accuracy. StreamContextNet was slightly behind CatBoost, but it was smaller than the previous neural ensemble and fast during batch prediction.

The models predict the bitrate choice recorded in the dataset. I did not connect the models to a live video player, so these results do not prove that they reduce buffering or improve playback quality. That would need to be tested in future work.

## Repository folders

```text
data/          Raw and processed data
docs/          Project notes and documentation
notebooks/     Data analysis and model experiments
reports/       Figures and progress reports
results/       Final results and inference benchmarks
src/           Data preparation and matching scripts
```

## Main files

- `src/match_network_data_past_only.py` matches each segment with an earlier network measurement.
- `src/prepare_model_dataset_past_only.py` prepares the final model dataset.
- `notebooks/02-monroe-model-comparison.ipynb` contains the model training and evaluation.
- `results/` contains the final result tables and inference benchmarks.

## Tools used

- Python
- Pandas
- NumPy
- Scikit-learn
- CatBoost
- PyTorch
- Matplotlib
- Seaborn
- Google Colab
- Git and GitHub