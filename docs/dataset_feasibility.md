# MONROE-AStream Dataset Feasibility Check

## Date

September 2026

## Purpose

The purpose of this check was to determine whether the MONROE-AStream dataset provides enough information to connect mobile-network measurements with video content.

## Dataset Confirmed

The MONROE MMSys 2018 video dataset was downloaded from Zenodo and extracted locally.

The MONROE-AStream section contains:

- Raw experiment results
- Mobile-network metadata
- Processed results
- Visualization resources

## Sample Experiment

The first sample inspected was experiment `609986` from the `no-basic` group.

The experiment contains the following information:

- Video name: Big Buck Bunny
- Streaming technology: DASH using MONROE-AStream
- Adaptation algorithm: Basic
- Node ID: 356
- Network interface: op0
- Mobile operator: Telia
- Experiment timestamp
- Runtime logs and experiment metadata

## Initial Finding

The experiment filename and JSON summary identify the exact video used during streaming. This confirms that video information can be connected with the corresponding experiment.

The next step is to inspect the detailed segment and buffer records to confirm whether individual two-second video segments can be matched with network measurements.

## Segment-Level Verification

Experiment `609986` contains a compressed archive with 41 files. These include 37 two-second Big Buck Bunny video segments, one AStream JSON file and one buffer CSV file.

The AStream JSON file contains:

- Playback type
- Segment information
- Playback information
- Video metadata

The buffer CSV contains:

- Unix timestamp
- Current playback time
- Current buffer size
- Playback state
- Player action
- Segment bitrate

The video files are numbered by segment, such as `bunny_2s1.m4s`, `bunny_2s2.m4s` and `bunny_2s3.m4s`. This provides a direct way to match visual features with individual streaming records.

## Feasibility Decision

The dataset is suitable for the proposed project.

The exact video is identified, individual video segments are available, segment-level streaming information is recorded, and timestamps are available for connecting application records with mobile-network measurements.

The visual-complexity component is therefore technically feasible.