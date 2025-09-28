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
from tools_annotations import loadAnnotations, loadAnnotations_RAW, saveAnnotations, loadUniqueVehicles, loadAnnotationsForFiltering
from _constants import video_path
from _constants import inference_annotations_path
from _constants import default_drawing_settings
from tools_homography import loadHomography, getFrameHomography, getTransformedRegionOfInterest
from tools_homography import transformAnnotations_CARTESIAN_2_PIX
from tools_frame_processing import processFrameAnnotations
from tools_video import renderAnnotatedVideo
from tools_trajectorization import generateTrajectories, determineUniqueTrajectoryLabels
from tools_trajectorization import generateEmptyTrajectoryLabelVehicleMap, loadTrajectoryLabelVehicleMap
from tools_filtering import calculateKalmanFilteredTrajectory, alignTrajectories, featureCalculation
from tools_trajectory_processing import processTrajectory_clean
from tools_trajectory_filtering import reconstruct_trajectories_cvxopt
import numpy as np
import pickle
import pandas as pd
import os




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

FPS = 25
REL_FRAMES = {
    "DJI_20240906103036_0003_D.MP4": {
        "PART_1": [12*FPS, 78*FPS],   # 6 bikes
        "PART_2": [97*FPS, 138*FPS],  # 10 bikes
        "PART_3": [208*FPS, 214*FPS], # 10 bikes
        "PART_4": [225*FPS, 6154],   # 14 bikes
        
        "PART_2X": [2425, 3720],
        "PART_3X": [4800, 5350],
    },
    "DJI_20240906103442_0004_D.MP4": {
        # "PART_1": [0*FPS, 55*FPS],    # 14 bikes
        # "PART_2": [114*FPS, 180*FPS], # 19 bikes
        
        "PART_1X": [0, 1695],
        "PART_2X": [2850, 5750],
    },    
    "DJI_20240906103850_0005_D.MP4": {
        "PART_1": [13*FPS, 82*FPS],   # 22 bikes
        
        "PART_1X": [325, 2500],
    },
    
    
    "DJI_20240906104511_0007_D.MP4": {
        "PART_1": [18*FPS, 85*FPS],   # 20 bikes
        "PART_2": [137*FPS, 210*FPS], # 20 bikes
        "PART_3": [210*FPS, 6128],   # 20 bikes
        
        "PART_1X": [200, 2805],
        "PART_23X": [3000, 6120],
    },
    "DJI_20240906104917_0008_D.MP4": {
        "PART_1": [71*FPS, 131*FPS],    # 19 bikes
        "PART_2": [172*FPS, 208*FPS],   # 20 bikes
        
        "PART_1X": [1475, 3775],
        "PART_2X": [4100, 5500],
    },
    
    
    "DJI_20240906105321_0009_D.MP4": {
        "PART_1": [6*FPS, 14*25],   # 13 bikes
    },
    "DJI_20240906105621_0010_D.MP4": {
        "PART_1": [14*FPS, 37*FPS],     # 6 bikes
        "PART_2": [50*FPS, 76*FPS],     # 9 bikes
        "PART_3": [90*FPS, 115*FPS],    # 12 bikes
        "PART_4": [123*FPS, 130*FPS],   # 16 bikes
        "PART_5": [130*FPS, 148*FPS],   # 17 bikes
        "PART_6": [238*FPS, 6138],      # 17 bikes
        
        "PART_5X": [3250, 4050],
        "PART_6X": [5750, 6130],
    },
    "DJI_20240906110027_0011_D.MP4": {
        # "PART_1": [0*FPS, 69*FPS],  # 17 bikes
        # "PART_2": [101*FPS, 132*FPS],   # 17 bikes
        # "PART_3": [140*FPS, 175*FPS],   # 17 bikes
        # "PART_4": [187*FPS, 220*FPS],   # 17 bikes
        # "PART_5": [234*FPS, 6122],   # 17 bikes
        
        # "PART_1X": [0, 2175],
        "PART_2345X": [2275, 6120],
    },
    "DJI_20240906110432_0012_D.MP4": {
        "PART_1": [0*FPS, 25*FPS],  # 17 bikes
    },
}





# #############################################################################
# LOADING - FILES
# #############################################################################
# VIDEO
video_file_path = video_path+RELEVANT_VIDEO
num_frames =  getNumberOfFramesFromVideo(video_file_path)
# # ANNOTATIONS
# annotations = loadAnnotations(inf_file)
# annotations = loadAnnotations_RAW(inference_annotations_path+RELEVANT_VIDEO, num_frames)
# HOMOGRAPHY
df_homography = loadHomography("../data/1_homography/circles/"+RELEVANT_VIDEO+"_homography3.txt")
# print( sum([len(annotations[an]) for an in annotations]))




"""
# #############################################################################
# STEP 1: SINGLE FRAME PROCESSING
# #############################################################################
processed_annotations = {}
processed_annotations_pix = {}
for frame_counter in range(0, num_frames):
    frame_annotations = annotations[frame_counter]
    frame_homography = getFrameHomography(df_homography, frame_counter)
    processed_frame_annotations = processFrameAnnotations(frame_annotations, frame_homography)
    processed_frame_annotations2 = []
    for ann in processed_frame_annotations:
        ann = [ann [0]] + [float(x) for x in ann [1:]]
        processed_frame_annotations2.append(ann)
    processed_frame_annotations = processed_frame_annotations2
    processed_annotations[frame_counter] = processed_frame_annotations
    processed_annotations_pix[frame_counter] = transformAnnotations_CARTESIAN_2_PIX(processed_frame_annotations, frame_homography)
# print(sum([len(processed_annotations[an]) for an in processed_annotations]))
saveAnnotations("../data/2_frame_processed/"+RELEVANT_VIDEO+".txt", processed_annotations)
saveAnnotations("../data/2_frame_processed/"+RELEVANT_VIDEO+"_PIX.txt", processed_annotations_pix)

# elements = {
#     "homography": df_homography,
#     "vehicle_annotations": processed_annotations_pix,
# }
# drawing_settings = default_drawing_settings.copy()
# drawing_settings["vehicle_annotations"]["draw_alpha"] = 1.0
# drawing_settings["vehicle_annotations"]["line_width"] = 1.5
# renderAnnotatedVideo(video_file_path_source=video_file_path, 
#                       video_file_path_destination="Test_"+RELEVANT_VIDEO, 
#                       elements=elements, 
#                       design=drawing_settings, 
#                       # start_frame=25*11,
#                       # end_frame=25*12,
#                       # end_frame=25*2,
#                       print_status=True)
"""





"""
# #############################################################################
# STEP 2: TRAJECTORY GENERATION
# #############################################################################
processed_annotations_all = loadAnnotations("../data/2_frame_processed/"+RELEVANT_VIDEO+".txt")

for part in REL_FRAMES[RELEVANT_VIDEO]:
    print(">>", part, REL_FRAMES[RELEVANT_VIDEO][part])
    # continue
    processed_annotations = {}
    for frame_nr in range(REL_FRAMES[RELEVANT_VIDEO][part][0], REL_FRAMES[RELEVANT_VIDEO][part][1]+1):
        if frame_nr in processed_annotations_all:
            processed_annotations[frame_nr] = processed_annotations_all[frame_nr]
        else:
            processed_annotations[frame_nr] = []
    trajectorized_annotations = generateTrajectories(processed_annotations, print_status=True)
    saveAnnotations("../data/3_A_trajectorized_unlabelled/"+RELEVANT_VIDEO+"_"+part+".txt", trajectorized_annotations)    
    unique_trajectory_labels = determineUniqueTrajectoryLabels(trajectorized_annotations)
    map_file = "../data/3_B_trajectorized_mapping/"+RELEVANT_VIDEO+"_"+part+".txt"
    generateEmptyTrajectoryLabelVehicleMap(map_file, unique_trajectory_labels)
    # HERE YOU NEED TO MANUALLY EDIT THE MAP_FILE BEFORE LOADING
    # trajectory_vehicle_map = loadTrajectoryLabelVehicleMap(map_file)
    # see app_manual_labelling.py
"""




# """
# #############################################################################
# STEP 3: EXTENDED KALMAN FILTERING
# #############################################################################

# Determine Kalman Filter Parameters
Q_k_hbb = np.diag([1.0, 1.0, 1.0, 1.0, 1.0]) # P_0.copy() # covariance matrix of error of state
R_k_hbb = np.diag([1.0, 1.0, 1.0, 1.0, 1.0]) # P_0.copy() # covariance matrix of error of output
Q_k_obb = np.diag([1.0, 1.0, 1.0, 1.0, 1.0]) # P_0.copy() # covariance matrix of error of state
R_k_obb = np.diag([1.0, 1.0, 1.0, 1.0, 1.0]) # P_0.copy() # covariance matrix of error of output

# Determine Video parameters
def generateLinearInterpolation(veh_trajectory_raw, n_stepper):
    veh_trajectory_interp = veh_trajectory_raw.set_index('frame_nr')
    new_index = range(veh_trajectory_interp.index.min(), 
                  veh_trajectory_interp.index.max() + 1, n_stepper)
    veh_trajectory_interp = (
        veh_trajectory_interp
        .reindex(new_index)
        .interpolate(method='linear')  # or method='time' if temporal consistency is crucial
        .reset_index()
        .rename(columns={'index': 'frame_nr'})
    )
    return veh_trajectory_interp

for part in REL_FRAMES[RELEVANT_VIDEO]:# REL_FRAMES[RELEVANT_VIDEO]: #["PART_1"]:# REL_FRAMES[RELEVANT_VIDEO]:
    print(">>", part, REL_FRAMES[RELEVANT_VIDEO][part])
    # Determine File parameters
    annotation_file = "../data/3_C_vehiclized/"+RELEVANT_VIDEO+"_"+part+".txt"
    target_output_file = "../data/4_kalman_filtered/"+RELEVANT_VIDEO.replace(".MOV", "")+"_"+part+"/"
    
    unique_vehicles = loadUniqueVehicles(annotation_file)
    for selected_vehicle in unique_vehicles:
        if selected_vehicle == "UNDEFINED":
            continue
        print(annotation_file, selected_vehicle, "...")    
            # Load Raw Data
        veh_trajectory_raw = loadAnnotationsForFiltering(annotation_file, selected_vehicle, REL_FRAMES[RELEVANT_VIDEO][part])
        veh_trajectory_raw = featureCalculation(veh_trajectory_raw, FPS, obb=False)
        veh_trajectory_raw = veh_trajectory_raw.reset_index()
        del veh_trajectory_raw["index"]
        first_frame = veh_trajectory_raw["frame_nr"].iloc[0]
        last_frame = veh_trajectory_raw["frame_nr"].iloc[-1]  
    
            # Linearly connect Raw Data
        veh_trajectory_lin = generateLinearInterpolation(veh_trajectory_raw, n_stepper=1)
        veh_trajectory_raw = generateLinearInterpolation(veh_trajectory_raw, n_stepper=5)

            # Prepare Lin Data For Alignment
        veh_trajectory_lin["measurement_available"] = 1
        veh_trajectory_lin["state1"] = veh_trajectory_lin["x"]
        veh_trajectory_lin["state2"] = veh_trajectory_lin["y"]
        veh_trajectory_lin["state3"] = veh_trajectory_lin["angle_estim_final_forward"]
        veh_trajectory_lin["state4"] = veh_trajectory_lin["v_estimation_forward"]
        veh_trajectory_lin["state5"] = veh_trajectory_lin["angle_vel_estimation_backward"]
        veh_trajectory_lin = veh_trajectory_lin[["frame_nr", "time", "measurement_available", "x", "y", "state1", "state2", "state3", "state4", "state5"]]
        
            # Calculate Kalman Filtered Trajectory
        kalman_filtered_trajectory_rts_hbb = calculateKalmanFilteredTrajectory(veh_trajectory_raw, Q_k_hbb, R_k_hbb, first_frame, last_frame, FPS, obb=False)
        kalman_filtered_trajectory_rts_hbb = alignTrajectories(veh_trajectory_lin, kalman_filtered_trajectory_rts_hbb)       

            # Save Calculated Trajectories
        if not os.path.exists(target_output_file):
            os.mkdir(target_output_file)
        kalman_filtered_trajectory_rts_hbb.to_csv(target_output_file+selected_vehicle+"_hbb.csv",index=False)
# """

# import matplotlib.pyplot as plt
# plt.figure()
# plt.subplot(2,2,1)
# plt.plot(veh_trajectory_raw["frame_nr"], veh_trajectory_raw["x"], label="raw")
# plt.scatter(veh_trajectory_raw["frame_nr"], veh_trajectory_raw["x"], label="raw")
# plt.plot(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["x"], label="HBB filtered")
# plt.scatter(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["x"], label="HBB filtered")
# plt.legend()
# plt.subplot(2,2,2)
# plt.plot(veh_trajectory_raw["frame_nr"], veh_trajectory_raw["y"], label="raw")
# plt.scatter(veh_trajectory_raw["frame_nr"], veh_trajectory_raw["y"], label="raw")
# plt.plot(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["y"], label="HBB filtered")
# plt.scatter(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["y"], label="HBB filtered")
# plt.subplot(2,2,3)
# plt.plot(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["state3"], label="HBB filtered")
# plt.scatter(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["state3"], label="HBB filtered")
# plt.subplot(2,2,4)
# plt.plot(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["state4"], label="HBB filtered")
# plt.scatter(kalman_filtered_trajectory_rts_hbb["frame_nr"], kalman_filtered_trajectory_rts_hbb["state4"], label="HBB filtered")
# plt.legend()



# """
# #############################################################################
# STEP 4: TRAJECTORY PROCESSING
# #############################################################################

for part in REL_FRAMES[RELEVANT_VIDEO]: # ["PART_1"]:# REL_FRAMES[RELEVANT_VIDEO]:
    video_trajectory_path = "../data/4_kalman_filtered/"+RELEVANT_VIDEO.replace(".MOV", "")+"_"+part+"/"
    vehiclized_file_path = "../data/3_C_vehiclized/"+RELEVANT_VIDEO+"_"+part+".txt"
    trajectory_type = "hbb"
    target_output_file = "../data/6_final_trajectories/"+RELEVANT_VIDEO+"_"+part+".txt"
    
    final_trajectory_df = processTrajectory_clean(video_trajectory_path, vehiclized_file_path, 
                                                  trajectory_type, REL_FRAMES[RELEVANT_VIDEO][part])
    final_trajectory_df.to_csv(target_output_file, index=False)
    
# # # Code to display raw and Kalman filtered trajectories to compare
# # part = "PART_1"
# # # E.G: BICYCLE_1
# selected_vehicle = "BICYCLE_1"
# annotation_file = "../data/3_C_vehiclized/"+RELEVANT_VIDEO+"_"+part+".txt"
# df_raw = loadAnnotationsForFiltering(annotation_file, selected_vehicle, REL_FRAMES[RELEVANT_VIDEO][part])
# df_filtered_hbb = pd.read_csv("../data/4_kalman_filtered/"+RELEVANT_VIDEO.replace(".MOV", "")+"_"+part+"/"+selected_vehicle+"_hbb"+".csv")

# import matplotlib.pyplot as plt
# plt.subplot(1,2,1)
# plt.plot(df_raw["frame_nr"], df_raw["x"], label="raw")
# plt.plot(df_filtered_hbb["frame_nr"], df_filtered_hbb["x"], label="HBB filtered")
# plt.legend()
# plt.subplot(1,2,2)
# plt.plot(df_raw["frame_nr"], df_raw["y"], label="raw")
# plt.plot(df_filtered_hbb["frame_nr"], df_filtered_hbb["y"], label="HBB filtered")
# plt.legend()

# """




"""
# #############################################################################
# STEP 5: TRAJECTORY RECONSTRUCTION
# #############################################################################

vehicle_trajectory_final_path = "../data_trajectories/6_final_trajectories/"
vehicle_dynamics_path = "../data_trajectories/5_vehicle_information/vehicle_dynamics/"
vehicle_trajectory_reconstructed_path = "../data_trajectories/7_final_trajectories_reconstructed/"

with open(vehicle_dynamics_path+"accel_capacity_interpolator.pkl", "rb") as f:
    accel_max_spl = pickle.load(f)
with open(vehicle_dynamics_path+"decel_capacity_interpolator.pkl", "rb") as f:
    decel_min_spl = pickle.load(f)
def storeRelaxVars(wc1, wc2, file):
    f = open(file, "w+")
    f.write(str(wc1))
    f.write("\n")
    f.write(str(wc2))
    f.write("\n")
    f.close()
    
df_final_traj = pd.read_csv(vehicle_trajectory_final_path + RELEVANT_VIDEO + ".txt", sep=",")
# df_final_traj = df_final_traj[df_final_traj["Frame_ID"]<=6540] # FOR VIDEO 'DJI_0940.MOV'
df_reconst_traj, worst_case_relax_1, worst_case_relax_2 = reconstruct_trajectories_cvxopt(df_final_traj, accel_max_spl, decel_min_spl)
df_reconst_traj.to_csv(vehicle_trajectory_reconstructed_path+RELEVANT_VIDEO+".txt", index=False)
storeRelaxVars(worst_case_relax_1, worst_case_relax_2, vehicle_trajectory_reconstructed_path + RELEVANT_VIDEO + "_wc.txt")
"""