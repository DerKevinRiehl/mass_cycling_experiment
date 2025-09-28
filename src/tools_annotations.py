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
import pandas as pd
import numpy as np



# #############################################################################
# METHODS
# #############################################################################

def calculate_centroid(coords):
    # Ensure coordinates are paired and closed
    points = [(coords[i], coords[i+1]) for i in range(0, len(coords), 2)]
    if points[0] != points[-1]:
        points.append(points[0])  # Close the polygon
    # Initialize variables
    A = 0  # Area
    C_x = 0  # Centroid x-coordinate
    C_y = 0  # Centroid y-coordinate
    for i in range(len(points) - 1):
        x_i, y_i = points[i]
        x_next, y_next = points[i + 1]
        cross_product = x_i * y_next - x_next * y_i
        A += cross_product
        C_x += (x_i + x_next) * cross_product
        C_y += (y_i + y_next) * cross_product
    A *= 0.5
    C_x /= (6 * A)
    C_y /= (6 * A)
    
    return C_x, C_y

def loadAnnotations_RAW(folder, num_frames, include=["cvf2f", "pln", "seg"]):
    annotations = {}
    for frame_nr in range(0, num_frames):
        annotations[frame_nr] = []
    # Load CVF2F
    if "cvf2f" in include:
        df = pd.read_csv(folder+"_annotation_cvf2f.txt", sep="\t", header=None, names=["frame_nr", "circle_label", "circle_area", "x", "y"])
        for idx, row in df.iterrows():
            new_entry = ["CVF2F", float(row["x"]), float(row["y"]), -1, -1, -1, 1.0]
            annotations[row["frame_nr"]].append(new_entry)
    # Load YOLO PLN
    if "pln" in include:
        df = pd.read_csv(folder+"_annotation_pln.txt", sep="\t", header=None, names=["frame_nr", "annotation_class", "x", "y", "w", "h", "angle", "confidence"])
        for idx, row in df.iterrows():
            new_entry = ["PLN_"+str(row["annotation_class"]), float(row["x"]), float(row["y"]), float(row["w"]), float(row["h"]), float(row["angle"]), float(row["confidence"])]
            annotations[int(row["frame_nr"])].append(new_entry)
    # Load YOLO SEG
    if "seg" in include:
        f = open(folder+"_annotation_seg.txt", "r")
        content = f.read()
        f.close()
        content = content.split("\n")[:-1]
        for line in content:
            parts = line.split("\t")[:-1]
            frame_nr = int(parts[0])
            ann_class = int(parts[1])
            coordinates = parts[2:]
            coordinates = [float(x) for x in coordinates]
            if len(coordinates)>=6:
                centroid = calculate_centroid(coordinates)
                new_entry = ["SEG_"+str(ann_class), centroid[0], centroid[1], -1, -1, -1, 1.0]
                annotations[frame_nr].append(new_entry)
            elif len(coordinates)>=2:
                new_entry = ["SEG_"+str(ann_class), coordinates[0], coordinates[1], -1, -1, -1, 1.0]
                annotations[frame_nr].append(new_entry)
    return annotations

def loadAnnotations(annotation_file: str):
    """
    This method loads all annotations from a given file.

    Parameters
    ----------
    annotation_file : str
        The path to the annotation file.
        
    Returns
    -------
    annotations: dict
        The annotations. Each key represents a frame number. Each value is a list
        of single annotations. Each single annotation is a list of elements,
        including: [annotation_type, position_x, position_y, width, height, angle, confidence].
        The annotation_type depends on the DOTA dataset classification scheme.
        The position, width and height are coordinate-system specific, e.g.
        pixel coordinates, Cartesian coordinates, or lane coordinates.
        The angle is in radians. The confidence is in %, and output of the neural
        network used for annotation.
    """
    if annotation_file.endswith(".zip"):
        df = pd.read_csv(annotation_file, compression="zip", sep="\t", header=None)
    else:
        df = pd.read_csv(annotation_file, sep="\t", header=None)
    if df.iloc[:,df.shape[1]-1].dropna().shape[0]==0:
        df = df.iloc[:,:-1]
    columns = df.shape[1]
    annotations = {}
    for idx, row in df.iterrows():
        frame_no = int(row[0])
        if frame_no not in annotations:
            annotations[frame_no] = []
        values = []
        for x in range(1, columns):
            values.append(row[x])
        annotations[frame_no].append(values)
    return annotations

def saveAnnotations(annotation_file, annotations):
    """
    This method saves all annotations to a given file.

    Parameters
    ----------
    annotation_file : str
        The path to the annotation file.
    annotations: dict
        The annotations to be stored.
    """
    fWriter = open(annotation_file, "w+")
    for frame_nr in annotations:
        frame_annotations = annotations[frame_nr]
        for annotation in frame_annotations:
            fWriter.write(str(frame_nr))
            fWriter.write("\t")
            for valIdx in range(0, len(annotation)):
                val = annotation[valIdx]
                fWriter.write(str(val))
                if not valIdx==len(annotation)-1:
                    fWriter.write("\t")
            fWriter.write("\n")
    fWriter.close()



def loadUniqueVehicles(annotation_file: str):
    """
    This method loads the labels of all unique vehicles mentioned in the given file.
    
    Parameters
    ----------
    annotation_file : str
        The path to the annotation file.
        
    Returns
    -------
    unique_vehicles: list[str]
        A list with all unique, mentioned vehicle labels.
    """
    raw_annotations = pd.read_csv(annotation_file, header=None, sep="\t", names=["frame_nr", "obj_type", "x", "y", "w", "h", "angle_rad", "confid", "trajectory", "vehicle"])
    unique_vehicles = list(set(raw_annotations["vehicle"].tolist()))
    if np.nan in unique_vehicles:
        unique_vehicles.remove(np.nan)
    return unique_vehicles

def loadAnnotationsForFiltering(annotation_file: str, selected_vehicle, selected_time_frames):
    """
    This method loads the annotations as a dtaframe, suitable for the Kalman filtering procedure.
    
    Parameters
    ----------
    annotation_file : str
        The path to the annotation file.
    selected_vehicle: str
        The specific, selcted vehicle the annotations shall be loaded for.
    selected_time_frames: list[int]
        List of two integers, specifying first and last frame that the filtering should analyse.
        
    Returns
    ----------
    veh_annotations: pd.DataFrame
        
    """
    raw_annotations = pd.read_csv(annotation_file, header=None, sep="\t", names=["frame_nr", "obj_type", "x", "y", "w", "h", "angle_rad", "confid", "trajectory", "vehicle"])
    veh_annotations = raw_annotations[raw_annotations["vehicle"] == selected_vehicle]
    veh_annotations = veh_annotations[["frame_nr", "x", "y", "w", "h", "angle_rad"]]
    veh_annotations = veh_annotations[veh_annotations["frame_nr"]>=selected_time_frames[0]]
    veh_annotations = veh_annotations[veh_annotations["frame_nr"]<=selected_time_frames[1]]
    return veh_annotations
