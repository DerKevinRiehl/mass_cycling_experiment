# Imports
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import pandas  as pd
import numpy as np

# method
def extractCircle(frame, tollerance_dist = 200, min_radius = 200, max_radius=400):
    # Detect circles
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 
                               dp=10, 
                               minDist=1000,
                               param1=50, 
                               param2=30, 
                               minRadius=min_radius, 
                               maxRadius=max_radius)

    # Detect circle closest to image center
    center_x, center_y = frame_res_w // 2, frame_res_h // 2
    closest_circle = None
    if circles is not None:
        circles = np.uint16(np.around(circles))
        closest_circle = None
        min_distance = float('inf')
        for circle in circles[0, :]:
            x, y, r = circle
            distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
            if distance < min_distance:
                min_distance = distance
                closest_circle = circle

    # accept only if reasonable circle
    if closest_circle is None:
        return None
    else:
        if min_distance < tollerance_dist:
            return closest_circle
        
def demoCircleExtraction():
    # FrameNumber
    frame_number = 1
    
    # Open the AVI file - Read First Frame
    video = cv2.VideoCapture('DJI_20240906110432_0012_D.MP4')
    video.set(cv2.CAP_PROP_POS_FRAMES, frame_number - 1)
    success, frame = video.read()
    video.release()
    frame_res_w = frame.shape[1]
    frame_res_h = frame.shape[0]
    
    # determine circle
    circle = extractCircle(frame, tollerance_dist = 200, min_radius = 200, max_radius=400)
    
    # Display
    plt.figure(figsize=(15, 5))
    
    # subplot 1
    plt.subplot(1,2,1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)
    plt.imshow(pil_image)
    plt.axis('off')  # Hide axes
    plt.title('First Frame of AVI Video')
            
    # subplot 2
    plt.subplot(1,2,2)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)
    plt.imshow(pil_image)
    plt.axis('off')  # Hide axes
    plt.title('Circles')
    # draw closest circle
    if circle is not None:
        x, y, r = circle
        cv2.circle(frame_rgb, (x, y), r, (255, 0, 0), 2)
        cv2.circle(frame_rgb, (x, y), 2, (255, 0, 0), 3)
        
    plt.imshow(frame_rgb)
    
    plt.tight_layout()
    plt.show()


import sys
movie = sys.argv[1]
print(movie)
print("====")

# FrameNumber
frame_number = 1

# Open the AVI file - Read First Frame
video = cv2.VideoCapture(movie)
video.set(cv2.CAP_PROP_POS_FRAMES, frame_number - 1)
success, frame = video.read()
video.release()
frame_res_w = frame.shape[1]
frame_res_h = frame.shape[0]

print(frame_res_w, frame_res_h)

# determine circle
print("start circle detection")
circle = extractCircle(frame, tollerance_dist = 200, min_radius = 200, max_radius=400)
print("end cirlce detection")

x,y,r = circle
print(x,y,r)
#import sys
#sys.exit(0)

"""
# If you want to see how it looks like
demoCircleExtraction()
"""


# Code to get the circle in all frames
video = cv2.VideoCapture(movie)
success, frame = video.read()
fW = open(movie+"_"+"homography.txt", "w+")
frame_ctr = 0
while success:
    # determine circle
    circle = extractCircle(frame, tollerance_dist = 200, min_radius = 200, max_radius=400)
    if circle is not None:
        x, y, r = circle    
    else:
        x, y, r = -1, -1, -1
    # write
    fW.write(str(frame_ctr))
    fW.write("\t")
    fW.write(str([[[x,y,r]]]))
    fW.write("\n")
    # next frame
    success, frame = video.read()
    frame_ctr += 1
    print(frame_ctr)
video.release()
fW.close()


# Code to smoothen the timeseries
    # load data
fR = open(movie+"_"+"homography.txt", "r")
content = fR.read()
fR.close()
lines = content.split("\n")[:-1]
numsA = []
numsB = []
numsC = []
for line in lines:
    valA = int(line.split("\t")[1].replace("[","").replace("]","").split(",")[0])
    valB = int(line.split("\t")[1].replace("[","").replace("]","").split(",")[1])
    valC = int(line.split("\t")[1].replace("[","").replace("]","").split(",")[2])
    numsA.append(valA)
    numsB.append(valB)
    numsC.append(valC)
    # replace -1 & filter smoothen
def zentrierter_median_filter(numsA, fensterbreite):
    if fensterbreite % 2 == 0:
        raise ValueError("Ey, die Fensterbreite muss ungerade sein, wa!")
    halbes_fenster = fensterbreite // 2
    ergebnis = []
    for i in range(len(numsA)):
        fenster = numsA[max(0, i - halbes_fenster):min(len(numsA), i + halbes_fenster + 1)]
        ergebnis.append(np.median(fenster))
    return ergebnis
def zentrierter_average_filter(numsA, fensterbreite):
    if fensterbreite % 2 == 0:
        raise ValueError("Ey, die Fensterbreite muss ungerade sein, wa!")
    halbes_fenster = fensterbreite // 2
    ergebnis = []
    for i in range(len(numsA)):
        fenster = numsA[max(0, i - halbes_fenster):min(len(numsA), i + halbes_fenster + 1)]
        ergebnis.append(np.average(fenster))
    return ergebnis
numsA2 = zentrierter_average_filter(zentrierter_median_filter(numsA, 5), 11)
numsB2 = zentrierter_average_filter(zentrierter_median_filter(numsB, 5), 11)
numsC2 = zentrierter_average_filter(zentrierter_median_filter(numsC, 5), 11)
    # save
fW = open(movie+"_"+"homography2.txt", "w+")
counter = 0
for line in lines:
    fW.write(str(counter))
    fW.write("\t")
    part = str([[[int(numsA2[counter]),int(numsB2[counter]),int(numsC2[counter])]]]).replace(",", "")
    fW.write(part)
    fW.write("\n")
    counter+=1
fW.close()
