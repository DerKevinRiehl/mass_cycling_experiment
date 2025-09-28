import cv2
from tools_video import extractFrameFromVideo
from _constants import video_path

# RELEVANT_VIDEO = "DJI_20240906103036_0003_D.MP4"
# RELEVANT_FRAME = 4800
# RELEVANT_FRAME_TO = 5200

# RELEVANT_VIDEO = "DJI_20240906103442_0004_D.MP4"
# RELEVANT_FRAME = 4500
# RELEVANT_FRAME_TO = 5750

# RELEVANT_VIDEO = "DJI_20240906103850_0005_D.MP4"
# RELEVANT_FRAME = 2050
# RELEVANT_FRAME_TO = 2500

# RELEVANT_VIDEO = 'DJI_20240906105321_0009_D.MP4'
# RELEVANT_FRAME = 6 * 25
# RELEVANT_FRAME_TO = 14 * 25

RELEVANT_VIDEO = "DJI_20240906110027_0011_D.MP4"
RELEVANT_FRAME = 5500
RELEVANT_FRAME_TO = 5850

# RELEVANT_VIDEO = "DJI_20240906110432_0012_D.MP4"
# RELEVANT_FRAME = 0
# RELEVANT_FRAME_TO = 25*25


# RELEVANT_VIDEO = "DJI_20240906105621_0010_D.MP4"
# RELEVANT_FRAME = 5750
# RELEVANT_FRAME_TO = 5950

# RELEVANT_VIDEO = "DJI_20240906104511_0007_D.MP4"
# RELEVANT_FRAME = 3000
# RELEVANT_FRAME_TO = 3430

# RELEVANT_VIDEO = "DJI_20240906104917_0008_D.MP4"
# RELEVANT_FRAME = 5200
# RELEVANT_FRAME_TO = 5500

    #     "PART_1": [14*FPS, 37*FPS],     # 6 bikes
    #     "PART_2": [50*FPS, 76*FPS],     # 9 bikes
    #     "PART_3": [90*FPS, 115*FPS],    # 12 bikes
    #     "PART_4": [123*FPS, 130*FPS],   # 16 bikes
    #     "PART_5": [130*FPS, 148*FPS],   # 17 bikes
    #     "PART_6": [238*FPS, 6138]       # 17 bikes
    # },


FRAME_SKIP = 10
BICYCLE = "BICYCLE_14"

video_file_path = video_path + RELEVANT_VIDEO

clicked = {"next": False}
last_points = []
max_clicks = int((RELEVANT_FRAME_TO-RELEVANT_FRAME) / FRAME_SKIP)
n_clicks = 0

def click_event(event, x, y, flags, params):
    if event == cv2.EVENT_LBUTTONDOWN:
        frame_number = params['frame']
        print(f"{frame_number}\t{x}\t{y}\t{BICYCLE}")
        last_points.append((x, y))
        if len(last_points) > 5:
            last_points.pop(0)
        clicked["next"] = True

window_name = "Image"
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, int(1.5*1280), int(1.5*720))

frame_sel = RELEVANT_FRAME
while frame_sel <= RELEVANT_FRAME_TO:
    success, frame = extractFrameFromVideo(video_file_path, frame_sel)
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    if not success:
        print(f"Failed to extract frame {frame_sel}.")
        break

    clicked["next"] = False
    cv2.setMouseCallback(window_name, click_event, {"frame": frame_sel})

    # Draw lines connecting the last 5 points
    if len(last_points) > 1:
        for i in range(1, len(last_points)):
            cv2.line(frame, last_points[i-1], last_points[i], (0, 0, 255), 2)
        # Optionally, draw circles at the points
        for pt in last_points:
            cv2.circle(frame, pt, 5, (0, 255, 0), -1)

    # Draw the string on the top left
    clicks_left = max(0, max_clicks - n_clicks)
    text = f"Clicks: {len(last_points)} done, {clicks_left} left"
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2, cv2.LINE_AA)
    
    cv2.imshow(window_name, frame)

    while True:
        key = cv2.waitKey(20) & 0xFF
        if key == 27:
            frame_sel = RELEVANT_FRAME_TO + 1
            break
        if clicked["next"]:
            break

    frame_sel += FRAME_SKIP
    n_clicks += 1

cv2.destroyAllWindows()
