"""
Consistent Vehicle Trajectory Extraction From Aerial Recordings Using Oriented Object Detection
-------------------------------------------
Authors:        Kevin Riehl, Shaimaa El-Baklish
Organization:   ETH Zürich, Switzerland, IVT - Institute for Transportation Planning and Systems
Development:    2024 - 2025
Submitted to:   Scientific Reports
-------------------------------------------
This example shows how to render a frame with different annotations.
"""


# #############################################################################
# IMPORTS
# #############################################################################
from tools_video import getNumberOfFramesFromVideo
from tools_annotations import loadAnnotations
from _constants import inference_annotations_path, trajectorized_labelled_path, trajectorized_unlabelled_path
from _constants import default_drawing_settings
from tools_homography import loadHomography, transformAnnotations_CARTESIAN_2_PIX, getFrameHomography
import pandas as pd
import numpy as np
from _constants import video_path




# #############################################################################
# CONSTANTS
# #############################################################################
FPS = 25
REL_FRAMES = {
    "DJI_20240906103036_0003_D.MP4": {
        "PART_1": [12*FPS, 78*FPS],   # 6 bikes
        "PART_2": [97*FPS, 138*FPS],  # 10 bikes
        "PART_3": [208*FPS, 214*FPS], # 10 bikes
        "PART_4": [225*FPS, 6154],   # 14 bikes
    },
    "DJI_20240906103442_0004_D.MP4": {
        "PART_1": [0*FPS, 55*FPS],    # 14 bikes
        "PART_2": [114*FPS, 180*FPS], # 19 bikes
    },    
    "DJI_20240906103850_0005_D.MP4": {
        "PART_1": [13*FPS, 82*FPS],   # 22 bikes
    },
    
    # "DJI_20240906104511_0007_D.MP4": {
    #     "PART_1": [18*FPS, 85*FPS],   # 20 bikes
    #     "PART_2": [137*FPS, 210*FPS], # 20 bikes
    #     "PART_3": [210*FPS, 6128],   # 20 bikes
    # },
    # "DJI_20240906104917_0008_D.MP4": {
    #     "PART_1": [71*FPS, 131*FPS],    # 19 bikes
    #     "PART_2": [172*FPS, 208*FPS],   # 20 bikes
    # },
    
    
    "DJI_20240906105321_0009_D.MP4": {
        "PART_1": [6*FPS, 14*25],   # 13 bikes
    },
    "DJI_20240906105621_0010_D.MP4": {
        "PART_1": [14*FPS, 37*FPS],     # 6 bikes
        "PART_2": [50*FPS, 76*FPS],     # 9 bikes
        "PART_3": [90*FPS, 115*FPS],    # 12 bikes
        "PART_4": [123*FPS, 130*FPS],   # 16 bikes
        "PART_5": [130*FPS, 148*FPS],   # 17 bikes
        "PART_6": [238*FPS, 6138]       # 17 bikes
    },
    "DJI_20240906110027_0011_D.MP4": {
        "PART_1": [0*FPS, 69*FPS],  # 17 bikes
        "PART_2": [101*FPS, 132*FPS],   # 17 bikes
        "PART_3": [140*FPS, 175*FPS],   # 17 bikes
        "PART_4": [187*FPS, 220*FPS],   # 17 bikes
        "PART_5": [234*FPS, 6122],   # 17 bikes
    },
    "DJI_20240906110432_0012_D.MP4": {
        "PART_1": [0*FPS, 25*FPS],  # 17 bikes
    },
}

for RELEVANT_VIDEO in REL_FRAMES:
    for RELEVANT_PART in REL_FRAMES[RELEVANT_VIDEO]:
        df_final_trajectory = pd.read_csv("../data/6_final_trajectories/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+".txt")
        unique_vehicles = df_final_trajectory["Vehicle_ID"].unique().tolist()

        f = open("../data/5_bicycle_information/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+".txt", "r")
        content = f.read()
        f.close()
        lines = content.split("\n")
        lines = [line.strip().split("\t")[0] for line in lines if line.strip().startswith("BICYCLE_")]
        
        if len(lines)!= len(set(lines)):
            print("DUPLICATE LINES IN here")
            print(RELEVANT_VIDEO, RELEVANT_PART)
            print()
                
        if len(unique_vehicles) != len(lines):
            print(RELEVANT_VIDEO, RELEVANT_PART)
            unique_vehicles = set(unique_vehicles)
            bicycle_vehicles = set(lines)
            missing_in_bicycle = unique_vehicles - bicycle_vehicles
            missing_in_trajectory = bicycle_vehicles - unique_vehicles
            if missing_in_bicycle:
                print("  Missing in bicycle_information:", missing_in_bicycle)
            if missing_in_trajectory:
                print("  Missing in final_trajectories:", missing_in_trajectory)