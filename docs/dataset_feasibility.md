# MONROE-AStream Dataset Feasibility Check

## Purpose

This check determined whether MONROE-AStream can connect video content, streaming performance and mobile-network measurements.

## Sample Experiment

Experiment `609986` was selected from the Norway Basic group.

It used:

- Big Buck Bunny video
- Two-second DASH segments
- Basic adaptation algorithm
- Node 356
- Interface op0
- Telia Norway

## Streaming Records

The experiment archive contains:

- 37 video segments
- A detailed DASH runtime log
- A buffer CSV file
- An experiment summary JSON file

The runtime log records segment numbers, filenames, bitrates, sizes, download durations and absolute timestamps.

The buffer CSV contains playback time, buffer size, playback state, player action and bitrate. Its `EpochTime` represents elapsed experiment time rather than a full Unix timestamp.

## Network Records

The device-modem metadata contains:

- Unix timestamps
- Node and interface identifiers
- Operator and frequency information
- RSRP
- RSRQ
- RSSI
- Cell and band information

A total of 38 network records were found for Node 356 and interface op0 during the experiment period.

## Combined Sample

All 37 downloaded video segments were matched with their nearest network measurements.

The largest time difference between a segment record and its matched network record was 7.32 seconds.

The combined sample contains:

- Segment number and filename
- Selected video bitrate
- Segment size
- Download duration
- Estimated throughput
- Operator, band and frequency
- RSRP, RSRQ and RSSI

## Feasibility Decision

The dataset is suitable for the project.

Video segments, streaming records and mobile-network measurements can be connected using timestamps. Visual-complexity features can later be extracted from the same numbered video segments and added to the combined data.