"""
TITLE OF PAPAER
-------------------------------------------
Authors:        Kevin Riehl, Shaimaa El-Baklish
Organization:   ETH Zürich, Switzerland, IVT - Institute for Transportation Planning and Systems
Development:    2024
Submitted to:   JOURNAL
-------------------------------------------
"""


# #############################################################################
# IMPORTS
# #############################################################################
from tools_video import getNumberOfFramesFromVideo
from tools_annotations import loadAnnotations, saveAnnotations
from _constants import video_path
from _constants import inference_annotations_path
from _constants import default_drawing_settings
from tools_homography import loadHomography, getFrameHomography, getTransformedRegionOfInterest, transformPointFrom_PIX_2_CARTESIAN
from tools_homography import transformAnnotations_CARTESIAN_2_PIX
from tools_frame_processing import processFrameAnnotations
from tools_video import renderAnnotatedVideo
from tools_trajectorization import generateTrajectories, determineUniqueTrajectoryLabels
from tools_trajectorization import generateEmptyTrajectoryLabelVehicleMap, loadTrajectoryLabelVehicleMap
import os
import pandas as pd




# #############################################################################
# CONSTANTS
# #############################################################################

# RELEVANT_VIDEO = "DJI_20240906103036_0003_D.MP4"
# RELEVANT_VIDEO = 'DJI_20240906103442_0004_D.MP4'
# RELEVANT_VIDEO = 'DJI_20240906103850_0005_D.MP4'
# RELEVANT_VIDEO = 'DJI_20240906104511_0007_D.MP4'
# RELEVANT_VIDEO = 'DJI_20240906104917_0008_D.MP4'
# RELEVANT_VIDEO = 'DJI_20240906105321_0009_D.MP4'
# RELEVANT_VIDEO = 'DJI_20240906105621_0010_D.MP4'
RELEVANT_VIDEO = 'DJI_20240906110027_0011_D.MP4'
# RELEVANT_VIDEO = 'DJI_20240906110432_0012_D.MP4'

# RELEVANT_PART = "PART_1"
# RELEVANT_PART = "PART_2"
# RELEVANT_PART = "PART_1X"
# RELEVANT_PART = "PART_23X"
RELEVANT_PART = "PART_2345X"
# RELEVANT_PART = "PART_2X"
# RELEVANT_PART = "PART_3X"
# RELEVANT_PART = "PART_5X"
# RELEVANT_PART = "PART_6X"
# RELEVANT_PART = "PART_3"
# RELEVANT_PART = "PART_4"
# RELEVANT_PART = "PART_5"
# RELEVANT_PART = "PART_6"








# #############################################################################
# LOADING - FILES
# #############################################################################
# VIDEO
video_file_path = video_path+RELEVANT_VIDEO
num_frames =  getNumberOfFramesFromVideo(video_file_path)
# HOMOGRAPHY
df_homography = loadHomography("../data/1_homography/circles/"+RELEVANT_VIDEO+"_homography3.txt")




# #############################################################################
# STEP 2: TRAJECTORY GENERATION
# #############################################################################

processed_annotations = loadAnnotations("../data/2_frame_processed/"+RELEVANT_VIDEO+".txt")
trajectorized_annotations = loadAnnotations("../data/3_A_trajectorized_unlabelled/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+".txt")
unique_trajectory_labels = determineUniqueTrajectoryLabels(trajectorized_annotations)
trajectory_vehicle_map = loadTrajectoryLabelVehicleMap("../data/3_B_trajectorized_mapping/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+".txt")


# """
# ONLY ACTIVATE FOR SHAIMAA ADDITIONAL X Dataset
frame_min = list(trajectorized_annotations.keys())[0]
frame_max = list(trajectorized_annotations.keys())[-1]
for frame in range(frame_min, frame_max+1):
    trajectorized_annotations[frame] = []
# """


# CONSIDER ONLY MANUAL_LABELLING
trajectory_vehicle_map2 = {}
for key in trajectory_vehicle_map:
    if key.startswith("MANUAL_"):
        trajectory_vehicle_map2[key] = trajectory_vehicle_map[key]
trajectory_vehicle_map = trajectory_vehicle_map2.copy()



if os.path.exists("../data/3_A_trajectorized_unlabelled/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+"_Manual.txt"):
    trajectorized_annotations_manual = loadAnnotations("../data/3_A_trajectorized_unlabelled/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+"_Manual.txt")
    for key in trajectorized_annotations_manual:
        lst_anns = []
        for el in trajectorized_annotations_manual[key]:
            el2 = el.copy()
            point = [el2[1], el2[2]]
            frame_homography = df_homography[df_homography["frame_nr"]==key].iloc[0].tolist()[1:]
            point_new = transformPointFrom_PIX_2_CARTESIAN(point, frame_homography)
            el2[1] = point_new[0]
            el2[2] = point_new[1]
            lst_anns.append(el2)
        trajectorized_annotations_manual[key] = lst_anns
    for key in trajectorized_annotations_manual:
        for el in trajectorized_annotations_manual[key]:
            trajectorized_annotations[key].append(el)

if os.path.exists("../data/3_A_trajectorized_unlabelled/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+"_ManualClick.txt"):
    df = pd.read_csv("../data/3_A_trajectorized_unlabelled/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+"_ManualClick.txt", sep="\t", header=None, 
                     names=["frame_nr", "x_cart", "y_cart", "bicycle_label"] )
    for idx, row in df.iterrows():
        frame_nr = row["frame_nr"]
        point = [row["x_cart"], row["y_cart"]]
        frame_homography = df_homography[df_homography["frame_nr"]==frame_nr].iloc[0].tolist()[1:]
        point_new = transformPointFrom_PIX_2_CARTESIAN(point, frame_homography)
        list_element = ["MAN_CLICK", point_new[0], point_new[1], 0.64, 1.80, -1, 1.0, "MANUAL_"+row["bicycle_label"]]
        if frame_nr in trajectorized_annotations:
            trajectorized_annotations[frame_nr].append(list_element)
        # else:
            # trajectorized_annotations[frame_nr] = [list_element]
            
def map_trajectories_to_vehicles(trajectorized_annotations, trajectory_vehicle_map, frame):
    ss = []
    for annotation in trajectorized_annotations[frame]:
        traj = annotation[-1]
        if not traj in trajectory_vehicle_map:
            continue
        veh = trajectory_vehicle_map[traj]
        veh = traj+"-"+veh
        if veh == "REMOVE":
            continue
        ss.append(annotation + [veh])
    return ss
vehiclized_annotations = {}
for frame in sorted(trajectorized_annotations):
    vehiclized_annotations[frame] = map_trajectories_to_vehicles(trajectorized_annotations, trajectory_vehicle_map, frame)

# import sys
# sys.exit(0)



# #############################################################################
# EXEMPLARY VISUALIZATION OF TRAJECTORY LABELS
# #############################################################################
import matplotlib.pyplot as plt

"""
plt.figure()
plt.suptitle(RELEVANT_VIDEO+" "+RELEVANT_PART, fontweight="bold")
# plt.subplot(1,2,1)
for traj in unique_trajectory_labels:
    trajectory_x = []
    trajectory_y = []
    for frame in trajectorized_annotations:
        annotations = trajectorized_annotations[frame]
        for ann in annotations:
            if ann[-1]==traj:
                trajectory_x.append(frame)
                trajectory_y.append(ann[1])
    if traj in trajectory_vehicle_map:
        if not trajectory_vehicle_map[traj]=="REMOVE":
            if trajectory_vehicle_map[traj]=="UNDEFINED" or "hid" in trajectory_vehicle_map[traj]:
                plt.plot(trajectory_x, trajectory_y)
                plt.scatter(trajectory_x, trajectory_y)
                plt.text(trajectory_x[0], trajectory_y[0], traj)
            else:
                plt.text(trajectory_x[0], trajectory_y[0], trajectory_vehicle_map[traj])
                plt.plot(trajectory_x, trajectory_y, color="gray")
                plt.scatter(trajectory_x, trajectory_y, color="gray")
plt.tight_layout()
 
plt.figure()
plt.suptitle(RELEVANT_VIDEO+" "+RELEVANT_PART, fontweight="bold")
# plt.subplot(1,2,2)
for traj in unique_trajectory_labels:
    trajectory_x = []
    trajectory_y = []
    for frame in trajectorized_annotations:
        annotations = trajectorized_annotations[frame]
        for ann in annotations:
            if ann[-1]==traj:
                trajectory_x.append(frame)
                trajectory_y.append(ann[2])
    if traj in trajectory_vehicle_map:
        if not trajectory_vehicle_map[traj]=="REMOVE":
            if trajectory_vehicle_map[traj]=="UNDEFINED" or "hid" in trajectory_vehicle_map[traj]:
                plt.plot(trajectory_x, trajectory_y)
                plt.scatter(trajectory_x, trajectory_y)
                plt.text(trajectory_x[0], trajectory_y[0], traj)
            else:
                plt.text(trajectory_x[0], trajectory_y[0], trajectory_vehicle_map[traj])
                plt.plot(trajectory_x, trajectory_y, color="gray")
                plt.scatter(trajectory_x, trajectory_y, color="gray")
plt.tight_layout()
"""
plt.figure()
plt.suptitle(RELEVANT_VIDEO+" "+RELEVANT_PART, fontweight="bold")
plt.subplot(1,2,1)
for bicycle in ["BICYCLE_1", "BICYCLE_2", "BICYCLE_3", "BICYCLE_4", "BICYCLE_5", "BICYCLE_6", "BICYCLE_7", "BICYCLE_8", "BICYCLE_9", "BICYCLE_10", "BICYCLE_11", "BICYCLE_12", "BICYCLE_13", "BICYCLE_14", "BICYCLE_15", "BICYCLE_16", "BICYCLE_17", "BICYCLE_18", "BICYCLE_19", "BICYCLE_20"]:
    trajectory_x = []
    trajectory_y = []
    for frame in vehiclized_annotations:
        annotations = vehiclized_annotations[frame]
        for ann in annotations:
            if ann[-1].split("-")[-1]==bicycle:
                trajectory_x.append(frame)
                trajectory_y.append(ann[1])
    plt.plot(trajectory_x, trajectory_y, label=bicycle)
    plt.scatter(trajectory_x, trajectory_y)
    # plt.text(trajectory_x[0], trajectory_y[0], bicycle)
plt.legend()
plt.subplot(1,2,2)
for bicycle in ["BICYCLE_1", "BICYCLE_2", "BICYCLE_3", "BICYCLE_4", "BICYCLE_5", "BICYCLE_6", "BICYCLE_7", "BICYCLE_8", "BICYCLE_9", "BICYCLE_10", "BICYCLE_11", "BICYCLE_12", "BICYCLE_13", "BICYCLE_14", "BICYCLE_15", "BICYCLE_16", "BICYCLE_17", "BICYCLE_18", "BICYCLE_19", "BICYCLE_20"]:
    trajectory_x = []
    trajectory_y = []
    for frame in vehiclized_annotations:
        annotations = vehiclized_annotations[frame]
        for ann in annotations:
            if ann[-1].split("-")[-1]==bicycle:
                trajectory_x.append(frame)
                trajectory_y.append(ann[2])
    plt.plot(trajectory_x, trajectory_y, label=bicycle)
    plt.scatter(trajectory_x, trajectory_y)
    # plt.text(trajectory_x[0], trajectory_y[0], traj)
plt.legend()
plt.tight_layout()


"""
plt.figure()
plt.suptitle(RELEVANT_VIDEO+" "+RELEVANT_PART, fontweight="bold")
plt.subplot(1,2,1)
for bicycle in ["BICYCLE_1", "BICYCLE_2", "BICYCLE_3", "BICYCLE_4", "BICYCLE_5", "BICYCLE_6", "BICYCLE_7", "BICYCLE_8", "BICYCLE_9"]:
    trajectory_x = []
    trajectory_y = []
    for frame in vehiclized_annotations:
        annotations = vehiclized_annotations[frame]
        for ann in annotations:
            if ann[-1].split("-")[-1]==bicycle:
                trajectory_x.append(frame)
                trajectory_y.append(ann[1])
                if (bicycle=="BICYCLE_6") and frame>1600:
                    plt.text(frame, ann[1], str(ann[-1].split("-")[-2]))
    plt.plot(trajectory_x, trajectory_y, label=bicycle)
    plt.scatter(trajectory_x, trajectory_y)
plt.legend()
plt.subplot(1,2,2)
for bicycle in ["BICYCLE_1", "BICYCLE_2", "BICYCLE_3", "BICYCLE_4", "BICYCLE_5", "BICYCLE_6", "BICYCLE_7", "BICYCLE_8", "BICYCLE_9"]:
    trajectory_x = []
    trajectory_y = []
    for frame in vehiclized_annotations:
        annotations = vehiclized_annotations[frame]
        for ann in annotations:
            if ann[-1].split("-")[-1]==bicycle:
                trajectory_x.append(frame)
                trajectory_y.append(ann[2])
                if (bicycle=="BICYCLE_6" ) and frame>1600:
                    plt.text(frame, ann[2], str(ann[-1].split("-")[-2]))
    plt.plot(trajectory_x, trajectory_y, label=bicycle)
    plt.scatter(trajectory_x, trajectory_y)
    # plt.text(trajectory_x[0], trajectory_y[0], traj)
plt.legend()
plt.tight_layout()
"""

# import sys
# sys.exit(0)

# """
# #############################################################################
# STEP 3: SAVE
# #############################################################################
def map_trajectories_to_vehicles(trajectorized_annotations, trajectory_vehicle_map, frame):
    ss = []
    for annotation in trajectorized_annotations[frame]:
        traj = annotation[-1]
        if str(traj)=="nan":
            continue
        if not traj in trajectory_vehicle_map:
            continue
        veh = trajectory_vehicle_map[traj]
        if veh == "REMOVE" or veh=="UNDEFINED":
            continue
        ss.append(annotation + [veh])
    return ss
vehiclized_annotations = {}
for frame in trajectorized_annotations:
    vehiclized_annotations[frame] = map_trajectories_to_vehicles(trajectorized_annotations, trajectory_vehicle_map, frame)

vehiclized_annotations_no_duplicate = {}
for frame in vehiclized_annotations:
    vehiclized_annotations_no_duplicate[frame] = []
    unique_bikes = {}
    ctr = 0
    for el in vehiclized_annotations[frame]:
        if el[-1] not in unique_bikes:
            unique_bikes[el[-1]] = [ctr]
        else:
            unique_bikes[el[-1]].append(ctr)
            print("duplicated", el[-1], ctr, unique_bikes[el[-1]])
        ctr+=1
    for el in unique_bikes:
        if len(unique_bikes[el])==1:
            vehiclized_annotations_no_duplicate[frame].append(vehiclized_annotations[frame][unique_bikes[el][0]])
        else:
            concat_source_name = ""
            av_x = 0
            av_y = 0
            av_w = 0
            av_h = 0
            av_ang = 0
            av_conf = 0
            traj_name = ""
            bike_name = ""
            for ids in unique_bikes[el]:
                lst = vehiclized_annotations[frame][ids]
                concat_source_name += lst[0]+"_"
                av_x += lst[1]
                av_y += lst[2]
                av_w += lst[3]
                av_h += lst[4]
                av_ang += lst[5]
                av_conf += lst[6]
                traj_name += lst[7]+"_"
                bike_name = lst[8]
            av_x /= len(unique_bikes[el])
            av_y /= len(unique_bikes[el])
            av_w /= len(unique_bikes[el])
            av_h /= len(unique_bikes[el])
            av_ang /= len(unique_bikes[el])
            av_conf /= len(unique_bikes[el])
            vehiclized_annotations_no_duplicate[frame].append([concat_source_name, 
                                                               av_x,
                                                               av_y,
                                                               av_w,
                                                               av_h,
                                                               av_ang,
                                                               av_conf,
                                                               traj_name,
                                                               bike_name])

saveAnnotations("../data/3_C_vehiclized/"+RELEVANT_VIDEO+"_"+RELEVANT_PART+".txt", vehiclized_annotations_no_duplicate)
# """