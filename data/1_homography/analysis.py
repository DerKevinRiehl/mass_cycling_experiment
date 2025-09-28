import pandas as pd

videos = [
         'DJI_20240906103036_0003_D.MP4_homography2.txt',
         'DJI_20240906103442_0004_D.MP4_homography2.txt',
         'DJI_20240906103850_0005_D.MP4_homography2.txt',
         'DJI_20240906104511_0007_D.MP4_homography2.txt',
         'DJI_20240906104917_0008_D.MP4_homography2.txt',
         'DJI_20240906105321_0009_D.MP4_homography2.txt',
         'DJI_20240906105621_0010_D.MP4_homography2.txt',
         'DJI_20240906110027_0011_D.MP4_homography2.txt',
         'DJI_20240906110432_0012_D.MP4_homography2.txt']
videos = [
         'DJI_20240906103036_0003_D.MP4_homography3.txt',
         'DJI_20240906103442_0004_D.MP4_homography3.txt',
         'DJI_20240906103850_0005_D.MP4_homography3.txt',
         'DJI_20240906104511_0007_D.MP4_homography3.txt',
         'DJI_20240906104917_0008_D.MP4_homography3.txt',
         'DJI_20240906105321_0009_D.MP4_homography3.txt',
         'DJI_20240906105621_0010_D.MP4_homography3.txt',
         'DJI_20240906110027_0011_D.MP4_homography3.txt',
         'DJI_20240906110432_0012_D.MP4_homography3.txt']
# VID = 1

for VID in videos:
    f = open("circles/"+VID, "r")
    content = f.read()
    f.close()
    
    lines = content.split("\n")[:-1]
    frames = [int(line.split("\t")[0]) for line in lines]
    coordsX = [int(line.split("\t")[1].split(" ")[0].replace("[","").replace("]","").strip()) for line in lines]
    coordsY = [int(line.split("\t")[1].split(" ")[1].replace("[","").replace("]","").strip()) for line in lines]
    coordsR = [int(line.split("\t")[1].split(" ")[2].replace("[","").replace("]","").strip()) for line in lines]
    
    
    import matplotlib.pyplot as plt
    
    plt.figure()
    plt.title(str(VID)+" Video")
    plt.plot(frames, coordsX)
    plt.plot(frames, coordsY)
    plt.plot(frames, coordsR)