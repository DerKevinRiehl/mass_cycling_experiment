# mass_cycling_experiment

## Watch on Youtube:

<a href="https://www.youtube.com/watch?v=-UbFwMcpJNk"> <img src="fotos/Thumbnail.PNG" width="49%" /> </a>
<a href="https://www.youtube.com/watch?v=b4SxqPf-qpQ"> <img src="fotos/Thumbnail2.PNG" width="49%" /> </a> 


## Dataset:
[Dataset available on Zenodo 10.5281/zenodo.15124430](https://zenodo.org/records/15124431)


## Introduction:
This article presents aerial video recordings and trajectory data collected during a controlled mass-cycling experiment during the Cycling Research Board Annual Meeting in Zürich on 06th September 2024. 
28 cyclists were recorded for a total duration of 30 minutes with a drone from above, and bicycle trajectories were extracted using computer vision and Kalman filtering methodology. 
As part of the controlled experiment, the number of simultaneous cyclists on the track varied between 6 and 22, the lane width varied between 2.5 and 3.75m, and the flow was disrupted several times to observe acceleration and deacceleration manoeuvres.

The data provided in this article offers a valuable resource for researchers, industry representatives, public authorities, and other parties interested in the traffic flow dynamics of active modes of travel. 

This dataset can for instance be used to... 
- (i) explore traffic flow dynamics and a fundamental diagram for bicycles, and 
- (ii) train vehicle trajectory prediction models dedicated to bikes for safety applications in autonomous driving.


## Repository Structure
In this **GitHub Repository** you will find...
- `./data_trajectories` the trajectory dataset
- `./data/` the raw data / trajectories before final Extended Kalman Filtering
- `./src/` the source code used to generate the trajectories (see run instructions below)

In this **ReadMe** file you will find information on...
- Experiment Overview
- Video Overview
- Sequence Overview
- Trajectory Sequence Overview
- Bicycle Overview
- Installation & Run Instructions for Reproduction
- Acknowledgements
- Publications

## Experiment Overview

**Summary:** The mass-cycling experiment with 28 cycling participants took place on Sepetember 06th 2024 beginning from 10:15 AM at the ring road near Albert-Einstein-Garage at ETH Zürich Hönggerberg Campus (47.40848212879334, 8.505364636467988).

**Objectives:**
- To observe mass-cycling traffic dynamics in a controlled setup
- To record very long bicycle trajectories
- To produce the fundamental diagram (FD) of bicycle flow and collect behavioral parameters to calibrate microscopic simulation models

<table>
    <tr>
        <td> <img src= "fotos/foto_01.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_02.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_03.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_04.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_05.jpg" width="150px"/></td>
    </tr>
    <tr>
        <td> <img src= "fotos/foto_06.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_07.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_08.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_09.jpg" width="150px"/></td>
        <td> <img src= "fotos/foto_10.jpg" width="150px"/></td>
    </tr>
</table>

**Experiment Setup:**

<img src= "fotos/Map.PNG" /></td>

The red arrows represent possible entries for cars and trucks, that may disturb the experiment.
The red dots represent the helpers that stand on the inner ring and coordinate the experiment.
The cyclists ride between the helpers and the outer ring.
When cars or trucks approach, helpers are advised to stop the cyclists so that the motorized vehicles can pass.
Bicylists can enter the ring from one on-ramp (green point) and leave the ring from one off-ramp (blue point).
Resting participants wait in the designated waiting zone (black color).

**Experiment Schedule:**
- **Stage 1: Undersaturated state with a narrow lane width (2.5 m)**
Start with 6 cyclists. Add 3 cyclists every minute. With the gradual increment of the number of cyclists, we can produce the undersaturated traffic states on the FD. Some small disturbance may occur near the on-ramp when the density is large enough, creating some congested states.
- **Stage 2: Stop-and-go traffic with a narrow lane width (2.5 m)**
See if we can allow everyone from stage 1 to stay in the ring and continue stage 2. If it is too crowded, we may ask some to leave the ring first.
Every two minutes, one helper serves as a virtual traffic light to stop the flow in the ring for a while to create disturbance and backward propagating wave. The stopping time lengths: [10, 20, 30 s]. Depends on the number of participants we have. When they all stop, the helper switches to green.
- **Stage 3: Undersaturated state with a wide lane width (3.75 m)**
- **Stage 4: Stop-and-go traffic with a wide lane width (3.75 m)**
In stages 3 and 4, we do the same as in stages 1 and 2 but with wider lane width to 3.75 m.

**Guiding Principles & Intructions:**
- **Desired speed distribution:** To stimulate overtaking behavior, we assign each participant a desired speed. Ask the person to ride as close as possible to the assigned speed. Before the experiment starts, we let them draw lots from a box. There will be three speeds in the box: 10 km/h, 12.5 km/h, 15 km/h.
- **Right alignment principle:** Ask cyclists to stay on the right side (outer ring) when they don’t want to overtake. Only overtake on the left. Two overtaking maneuvers in parallel are not allowed.
- **Safety:** If any participant is tired, they can leave the ring from the off-ramp. If there are approaching cars or trucks, we let them pass. Always remember, safety is the most important thing!

**Contributors:** 
- The experiment was organized by Ying-Chuan Ni, Kevin Riehl, Dr. Anastasios Kouvelas, and Dr. Michail A. Makridis. 
- During the experiment, Ying-Chuan Ni, Shaimaa ElBaklish were coordinating the situation in the field, supported by the invited helpers: Linghang Sun, Kimia Chavoshi, Yifan Zhang, Qishen Zhou, Dr. Anastasios Kouvelas. 
- The drone was controlled by Martin Wieser, hired from ETH Zürich Multimedia Team.
- The bicycles were provided by Judith van den Hoeven and *VeloPlan GmbH*, and the experiment was promoted during the *Cycling Research Board Annual Meeting 2024 (CRB)* and the initiative *Pro Velo Kanton Zurich*.

## Video Overview
All videos were recorded with a *DJI Mini 4 Pro*, at a resolution of 3840 x 2160 pixels, and a rate of 25 frames per second.

| video_file | recording_time | duration | size | lane_with |
|------------|----------------|----------|------|-----------|
| DJI_20240906103036_0003_D.MP4 | 10:30:36, Sep 06 2024 | 04:06 | 3.50 GB | 2.50 m |
| DJI_20240906103442_0004_D.MP4 | 10:34:42, Sep 06 2024 | 04:07 | 3.50 GB | 2.50 m |
| DJI_20240906103850_0005_D.MP4 | 10:38:50, Sep 06 2024 | 04:08 | 3.50 GB | 2.50 m |
| DJI_20240906104511_0007_D.MP4 | 10:45:11, Sep 06 2024 | 04:05 | 3.50 GB | 2.50 m |
| DJI_20240906104917_0008_D.MP4 | 10:49:17, Sep 06 2024 | 04:04 | 3.50 GB | 2.50 m |
| DJI_20240906105321_0009_D.MP4 | 10:53:21, Sep 06 2024 | 00:56 | 836 MB | 2.50 m |
| DJI_20240906105621_0010_D.MP4 | 10:56:21, Sep 06 2024 | 04:05 | 3.50 GB | 3.75 m |
| DJI_20240906110027_0011_D.MP4 | 11:00:27, Sep 06 2024 | 04:04 | 3.50 GB | 3.75 m |
| DJI_20240906110432_0012_D.MP4 | 11:04:32, Sep 06 2024 | 00:28 | 426 MB | 3.75 m |
| | | | |
| | **Total** | 30:07 | 25.7 GB |

## Sequence Overview

| video_file | from | to | num_bicycles | description |
|-------------|-------------------------------|---------|------------|----------|
| DJI_20240906103036_0003_D.MP4 | 00:12 | 01:18 |  6 | 6 bikes, strong shadow |
| DJI_20240906103036_0003_D.MP4 | 01:18 | 01:37 |    | more bikes join the lane |
| DJI_20240906103036_0003_D.MP4 | 01:37 | 02:18 |  10 | 10 bikes, strong shadow |
| DJI_20240906103036_0003_D.MP4 | 02:18 | 03:28 |    | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906103036_0003_D.MP4 | 03:28 | 03:34 |  10 | 10 bikes, strong shadow |
| DJI_20240906103036_0003_D.MP4 | 03:34 | 03:45 |   | more bikes join the lane |
| DJI_20240906103036_0003_D.MP4 | 03:45 | end |   14 | 14 bikes, strong shadow |
| DJI_20240906103442_0004_D.MP4 | 00:00  | 00:55 |  14  | 14 bikes, strong shadow, should be connected with previous video |
| DJI_20240906103442_0004_D.MP4 | 00:55  | 01:38 |   | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906103442_0004_D.MP4 | 01:38  | 01:54 |        | more bikes join the lane                                 |
| DJI_20240906103442_0004_D.MP4 | 01:54  | 03:00 |  18           | 18 bikes, strong shadow                                  |
| DJI_20240906103442_0004_D.MP4 | 03:00  | end   |        | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906103850_0005_D.MP4| 00:13  | 01:22 |     22           | 22 bikes, strong shadow                             |
| DJI_20240906103850_0005_D.MP4| 01:22  | 02:16 |           | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906103850_0005_D.MP4| 02:16  | end   |        | drone initiates landing procedure                   |
| DJI_20240906104511_0007_D.MP4   | 00:00  | 00:18 |                  | bikes stop, motorcycles, trucks and cars cross intersection   |
| DJI_20240906104511_0007_D.MP4   | 00:18  | 01:25 |      20           | 20 bikes, weak shadow (one truck passes)                      |
| DJI_20240906104511_0007_D.MP4   | 01:25  | 02:17 |        | bikes stop, motorcycles, trucks and cars cross intersection   |
| DJI_20240906104511_0007_D.MP4   | 02:17  | 03:30 |  20           | 20 bikes, weak shadow                                         |
| DJI_20240906104511_0007_D.MP4   | 03:30  | end   |    20           | at 03:30 yingchuan causes congestion a little; 20 bikes, weak shadow |
| DJI_20240906104917_0008_D.MP4| 00:00  | 01:11 |    | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906104917_0008_D.MP4| 01:11  | 02:11 |   19           | 19 bikes, strong shadow                          |
| DJI_20240906104917_0008_D.MP4| 02:11  | 02:52 |           | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906104917_0008_D.MP4| 02:52  | 03:28 |   20           | 20 bikes, strong shadow                          |
| DJI_20240906104917_0008_D.MP4| 03:28  | end   |           | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906105321_0009_D.MP4 | 00:00  | 00:06 |       | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906105321_0009_D.MP4 | 00:06  | end   |   13           | 13 bikes drive out of circletersection                   |
| DJI_20240906105621_0010_D.MP4   | 00:00  | 00:14 |          | bikes enter                                           |
| DJI_20240906105621_0010_D.MP4   | 00:14  | 00:37 |  6            | 6 bikes, strong shadow                                |
| DJI_20240906105621_0010_D.MP4   | 00:37  | 00:50 |      | bikes enter                                           |
| DJI_20240906105621_0010_D.MP4   | 00:50  | 01:16 |   9            | 9 bikes, strong shadow                                |
| DJI_20240906105621_0010_D.MP4   | 01:16  | 01:30 |       | bikes enter                                           |
| DJI_20240906105621_0010_D.MP4   | 01:30  | 01:55 |    12           | 12 bikes, strong shadow                               |
| DJI_20240906105621_0010_D.MP4   | 01:55  | 02:03 |          | bikes enter                                           |
| DJI_20240906105621_0010_D.MP4   | 02:03  | 02:10 |  16           | 16 bikes, weak shadow                                 |
| DJI_20240906105621_0010_D.MP4   | 02:10  | 02:28 |  17           | 17 bikes, weak shadow                                 |
| DJI_20240906105621_0010_D.MP4   | 02:28  | 03:58 |      | bikes stop, motorcycles, trucks and cars cross intersection |
| DJI_20240906105621_0010_D.MP4   | 03:58  | end   |   17           | 17 bikes, weak shadow                                 |
| DJI_20240906110027_0011_D.MP4 | 00:00  | 01:09 |    17           | 17 bikes, weak shadow, should be connected with previous video   |
| DJI_20240906110027_0011_D.MP4 | 01:09  | 01:41 |         | bikes stop, motorcycles, trucks and cars cross intersection      |
| DJI_20240906110027_0011_D.MP4 | 01:41  | 02:12 |    17           | 17 bikes, weak shadow                                            |
| DJI_20240906110027_0011_D.MP4 | 02:12  | 02:20 |          | Yingchuan disturbs                                               |
| DJI_20240906110027_0011_D.MP4 | 02:20  | 02:55 |    17           | 17 bikes, weak shadow                                            |
| DJI_20240906110027_0011_D.MP4 | 02:55  | 03:07 |           | Yingchuan disturbs                                               |
| DJI_20240906110027_0011_D.MP4 | 03:07  | 03:40 |    17           | 17 bikes, weak shadow                                            |
| DJI_20240906110027_0011_D.MP4 | 03:40  | 03:54 |            | Yingchuan disturbs                                               |
| DJI_20240906110027_0011_D.MP4 | 03:54  | end   |       17           | 17 bikes, weak shadow                                            |
| DJI_20240906110432_0012_D.MP4 | 00:00  | 00:25 |     17           | 17 bikes, should be connected with previous video        |
| DJI_20240906110432_0012_D.MP4 | 00:25  | end   |               | bikes leaving         

## Trajectory Sequence Overview

| sequence_nr | video_file                    | sequence       | from_frame | to_frame | num_frames | num_bicycles |
|-------------|-------------------------------|------------|------------|----------|------------|--------------|
| 1           | DJI_20240906103036_0003_D.MP4 | PART_1     | 300        | 1950     | 1650       | 6            |
| 2           | DJI_20240906103036_0003_D.MP4 | PART_2X    | 2425       | 3725     | 1300       | 10           |
| 3           | DJI_20240906103036_0003_D.MP4 | PART_3X    | 4800       | 5350     | 550        | 10           |
| 4           | DJI_20240906103036_0003_D.MP4 | PART_4     | 5625       | 6154     | 529        | 14           |
| 5           | DJI_20240906103442_0004_D.MP4 | PART_1X    | 0          | 1700     | 1700       | 14           |
| 6           | DJI_20240906103442_0004_D.MP4 | PART_2X    | 2850       | 5750     | 2900       | 19           |
| 7           | DJI_20240906103850_0005_D.MP4 | PART_1X    | 325        | 2500     | 2175       | 22           |
| 8           | DJI_20240906104511_0007_D.MP4 | PART_1X    | 200        | 2800     | 1675       | 20           |
| 9           | DJI_20240906104511_0007_D.MP4 | PART_23X   | 3000       | 6128     | 3128       | 20           |
| 10          | DJI_20240906104917_0008_D.MP4 | PART_1X    | 1475       | 3775     | 2300       | 19           |
| 11          | DJI_20240906104917_0008_D.MP4 | PART_2X    | 4100       | 5500     | 1400       | 20           |
| 12          | DJI_20240906105321_0009_D.MP4 | PART_1     | 150        | 350      | 200        | 13           |
| 13          | DJI_20240906105621_0010_D.MP4 | PART_1     | 350        | 925      | 575        | 6            |
| 14          | DJI_20240906105621_0010_D.MP4 | PART_2     | 1250       | 1900     | 650        | 9            |
| 15          | DJI_20240906105621_0010_D.MP4 | PART_3     | 2250       | 2875     | 625        | 12           |
| 16          | DJI_20240906105621_0010_D.MP4 | PART_4     | 3075       | 3250     | 175        | 16           |
| 17          | DJI_20240906105621_0010_D.MP4 | PART_5X    | 3250       | 4050     | 800        | 17           |
| 18          | DJI_20240906105621_0010_D.MP4 | PART_6X    | 5750       | 6138     | 388        | 17           |
| 19          | DJI_20240906110027_0011_D.MP4 | PART_1X    | 0          | 2175     | 2175       | 17           |
| 20          | DJI_20240906110027_0011_D.MP4 | PART_2345X | 2275       | 6122     | 3847       | 17           |
| 21          | DJI_20240906110432_0012_D.MP4 | PART_1     | 0          | 625      | 625        | 17           |
| | | | | | |
| | | | | **total** | 29367 | 21 |

## Bicycle Overview

| BICYCLE_ID | bicycle | head | backpack | shirt | trowsers | shoes | skin | comments |
|-------------|-------------------------------|---------|------------|----------|------------|--------------|--------------|--------------|
| BICYCLE_1 | normal | red helmet | gray | blue | black | white | white | - |
| BICYCLE_2 | normal | black helmet | black | black | blue | white | white | - |
| BICYCLE_3 | normal | black helmet | - | darkblue | gray | black | white | - |
| BICYCLE_4 | normal | - | - | red | black | white | white | dotted shirt |
| BICYCLE_5 | normal | - | - | black | blue | - | white | - |
| BICYCLE_6 | normal | black helmet | black | lightblue | blue | white | white | - |
| BICYCLE_7 | normal | black helmet | - | blue | black | - | white | short trousers |
| BICYCLE_8 | normal | - | black | black | black | black sandals | white | - |
| BICYCLE_9 | cargo_bike | - | - | blue | gray | black | white | - |
| BICYCLE_10 | normal | - | - | lightblue | black | black | white | black line sholder |
| BICYCLE_11 | normal | - | - | white | beige | - | white | - |
| BICYCLE_12 | normal | black helmet | - | darkblue | gray | - | white | - |
| BICYCLE_13 | basket_front | - | - | white | black | white | white | short sleeves, female |
| BICYCLE_14 | normal | white hat | white | grayblue | white | white | white | - |
| BICYCLE_15 | normal | white helmet | - | blue | blue | black | white | long sleeves |
| BICYCLE_16 | normal | blue helmet | - | black | gray | black | white | short sleeves |
| BICYCLE_17 | cargo_bike | gray hat | - | beige | brown | blackwhite | white | - |
| BICYCLE_18 | normal | black hat | - | yellow | black | bluewhite | black | - |
| BICYCLE_19 | normal | gray hair | black | strongblue | blue | black | white | - |
| BICYCLE_20 | normal | black hair | - | black | blue | black | white | - |
| BICYCLE_21 | normal | blue helmet | - | strongblue | black | black | white | - |
| BICYCLE_22 | normal | - | - | darkblue | blue | black | white | - |
| BICYCLE_23 | normal | black helmet | - | black | beige | black | white | long open jacket |
| BICYCLE_24 | normal | - | - | darkblue | blue | brown | white | - |
| BICYCLE_26 | normal | white helmet | black | white | black | white | white | short sleeves, trowsers |
| BICYCLE_27 | normal | - | - | black | black | black | white | short sleeves |
| BICYCLE_28 | basket_back | black helmet | - | black | black | black | white | short sleeves, blauer gepäckträger |

## Installation & Run Instructions for Reproduction
The generation and processing of the video and trajectory data has been conducted following this methodology:
```
Consistent Vehicle Trajectory Extraction From Aerial Recordings Using Oriented Object Detection.
Riehl, K. and El-Baklish, S.K. and Kouvelas, T. and Makridis, M. 2025. (Scientific Reports).
```

Installation instructions and further instructions on the code in `./src/` and data in `./data` can be found in the methodology publication's GitHub repository: https://github.com/DerKevinRiehl/trajectory_analysis.


## Acknowledgements:
We would like to thank Catherine Elliot and the other organizers of the *Cycling Research Board Annual Meeting (CRB2024)*, and the initiative *Pro Velo Kanton Zurich* for promoting the mass-cycling experiment amongst all the experiment participants. Moreover, we would like to thank Judith van den Hoeven for facilitating the coordination with participants, and *Veloplan GmbH* for the provision of bikes. 

Research was partially funded by the "BikeZ: Model Suite for Mass Cycling as a Service Simulation" Innovation project supported by Innosuisse (grant agreement: 123.077 IP-SBM).

## Publications
```
BikeZ-ETH – A Mass-Cycling Trajectory Dataset from a Controlled Experiment (2026).
Riehl, K. and El-Baklish, S.K. and Ni, Y-C. and Kouvelas, A. and Makridis, M.
(Accepted in Scientific Data)
```
```
Quantifying Bicycle Flow Efficiency: Inference of the Fundamental Diagram from Experimental Observations (2026).
El-Baklish, S.K. and Riehl, K. and Ni, Y-C. and Kouvelas, A. and Makridis, M.
(Submitted to Nature Communications)
```
