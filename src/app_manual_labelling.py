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
from tools_homography import loadHomography, getFrameHomography, getTransformedRegionOfInterest
from tools_homography import transformAnnotations_CARTESIAN_2_PIX
from tools_frame_processing import processFrameAnnotations
from tools_video import renderAnnotatedVideo
from tools_trajectorization import generateTrajectories, determineUniqueTrajectoryLabels
from tools_trajectorization import generateEmptyTrajectoryLabelVehicleMap, loadTrajectoryLabelVehicleMap


# #############################################################################
# CONSTANTS
# #############################################################################


RELEVANT_VIDEO = 'DJI_20240906105321_0009_D.MP4'
RELEVANT_FRAME = 6*25+1
RELEVANT_PART = "PART_1"



RELEVANT_VIDEO = 'DJI_20240906105621_0010_D.MP4'
# RELEVANT_FRAME = 355
# RELEVANT_FRAME = 1250
# RELEVANT_FRAME = 90*25+1#+20
# RELEVANT_FRAME = 123*25+1#+20
# RELEVANT_FRAME = 130*25+1#+20
RELEVANT_FRAME = 238*25+1#+20
# RELEVANT_PART = "PART_1"
# RELEVANT_PART = "PART_2"
# RELEVANT_PART = "PART_3"
# RELEVANT_PART = "PART_4"
# RELEVANT_PART = "PART_5"
RELEVANT_PART = "PART_6"



RELEVANT_VIDEO = 'DJI_20240906110027_0011_D.MP4'
# RELEVANT_FRAME = 0*25+1#+20
# RELEVANT_FRAME = 101*25+1#+20
# RELEVANT_FRAME = 140*25+1#+20
# RELEVANT_FRAME = 187*25+1#+20
RELEVANT_FRAME = 250+234*25+1#+20        
# RELEVANT_PART = "PART_1"
# RELEVANT_PART = "PART_2"
# RELEVANT_PART = "PART_3"
# RELEVANT_PART = "PART_4"
RELEVANT_PART = "PART_5"



RELEVANT_VIDEO = 'DJI_20240906110432_0012_D.MP4'
RELEVANT_FRAME = 0*25+1#+20    
RELEVANT_PART = "PART_1"






RELEVANT_VIDEO = "DJI_20240906103036_0003_D.MP4"
# RELEVANT_FRAME = 12*25+1
# RELEVANT_FRAME = 97*25+1
# RELEVANT_FRAME = 208*25+1
RELEVANT_FRAME = 225*25+1+50
# RELEVANT_PART = "PART_1"
# RELEVANT_PART = "PART_2"
# RELEVANT_PART = "PART_3"
RELEVANT_PART = "PART_4"


        
RELEVANT_VIDEO = 'DJI_20240906103442_0004_D.MP4'      
# RELEVANT_FRAME = 0*25 
RELEVANT_FRAME = 114*25+1
# RELEVANT_PART = "PART_1"
RELEVANT_PART = "PART_2"



RELEVANT_VIDEO = "DJI_20240906103850_0005_D.mp4"
RELEVANT_FRAME = 13*25+1
RELEVANT_PART = "PART_1"



RELEVANT_VIDEO = 'DJI_20240906104511_0007_D.MP4'
RELEVANT_FRAME = 18*25+1
RELEVANT_FRAME = 137*25+1
RELEVANT_FRAME = 210*25+1
RELEVANT_PART = "PART_1"
RELEVANT_PART = "PART_2"
RELEVANT_PART = "PART_3"


RELEVANT_VIDEO = 'DJI_20240906104917_0008_D.MP4'
RELEVANT_FRAME = 71*25+1
RELEVANT_FRAME = 172*25+1
RELEVANT_PART = "PART_1"
RELEVANT_PART = "PART_2"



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


def map_trajectories_to_vehicles(trajectorized_annotations, trajectory_vehicle_map):
    vehiclized_annotations = {}
    vehiclized_annotations[RELEVANT_FRAME] = []
    for annotation in trajectorized_annotations[RELEVANT_FRAME]:
        traj = annotation[-1]
        if not traj in trajectory_vehicle_map:
            continue
        veh = trajectory_vehicle_map[traj]
        veh = traj+"-"+veh
        if veh == "REMOVE":
            continue
        #annotation.append(veh)
        vehiclized_annotations[RELEVANT_FRAME].append(annotation + [veh])
    return vehiclized_annotations


vehiclized_annotations = map_trajectories_to_vehicles(trajectorized_annotations, trajectory_vehicle_map)

"""
lst = []
for veh in vehiclized_annotations[RELEVANT_FRAME]:
    if "_24" in veh[-1]:
        lst.append(veh)
vehiclized_annotations[RELEVANT_FRAME] = lst
"""


# #############################################################################
# EXEMPLARY VISUALIZATION OF TRAJECTORY LABELS
# #############################################################################
from tools_video import extractFrameFromVideo, renderAnnotatedFrame
# VIDEO
succsss, frame = extractFrameFromVideo(video_file_path, RELEVANT_FRAME)
# ANNOTATIONS
frame_annotations = processed_annotations[RELEVANT_FRAME]
# HOMOGRAPHY
frame_homography = getFrameHomography(df_homography, RELEVANT_FRAME)

drawing_settings = default_drawing_settings.copy()
elements = {
    "homography": frame_homography,
    "labelled_vehicle_annnotations": transformAnnotations_CARTESIAN_2_PIX(vehiclized_annotations[RELEVANT_FRAME], frame_homography),
}
frame_finished = renderAnnotatedFrame(frame, elements, design=drawing_settings)
    
import matplotlib.pyplot as plt
plt.figure()
plt.title(RELEVANT_VIDEO+" "+RELEVANT_PART+" Frame: "+str(RELEVANT_FRAME))
plt.imshow(frame_finished)
# plt.show(block=True)