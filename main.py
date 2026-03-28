import cv2
import numpy as np

def process_video(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error: Could not open video.")
        return

    # 1. Read the very first frame to initialize our 'previous' frame
    ret, first_frame = cap.read()
    if not ret:
        print("Error: Could not read the first frame.")
        return
    
    # Resize and convert to grayscale (Optical Flow needs single-channel images)
    first_frame = cv2.resize(first_frame, (640, 360))
    prev_gray = cv2.cvtColor(first_frame, cv2.COLOR_BGR2GRAY)

    # 2. Create a blank HSV canvas to draw the optical flow
    hsv_mask = np.zeros_like(first_frame)
    hsv_mask[..., 1] = 255 # Set maximum Saturation so the colors pop

    print("Calculating Dense Optical Flow... Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video stream.")
            break
            
        frame = cv2.resize(frame, (640, 360))
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 3. THE CORE MATH: Calculate Dense Optical Flow (Farneback method)
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray, gray_frame, 
            None, 
            pyr_scale=0.5, levels=3, winsize=15, 
            iterations=3, poly_n=5, poly_sigma=1.2, flags=0
        )

        # 4. Convert the 2D flow vectors (dx, dy) into magnitude and angle
        magnitude, angle = cv2.cartToPolar(flow[..., 0], flow[..., 1])

        # 5. Map the math to our HSV canvas
        # Map angle to Hue (direction of movement)
        hsv_mask[..., 0] = angle * 180 / np.pi / 2
        
        # Normalize the magnitude to Value (speed of movement, 0-255 brightness)
        hsv_mask[..., 2] = cv2.normalize(magnitude, None, 0, 255, cv2.NORM_MINMAX)

        # Convert the HSV canvas back to standard BGR so OpenCV can display it
        optical_flow_bgr = cv2.cvtColor(hsv_mask, cv2.COLOR_HSV2BGR)

        # Display the live feeds
        cv2.imshow('Original Feed', frame)
        cv2.imshow('Dense Optical Flow', optical_flow_bgr)

        # 6. Update the 'previous' frame for the next loop iteration
        prev_gray = gray_frame

        if cv2.waitKey(30) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Ensure this matches the exact filename you downloaded
    video_source = 'samples_data_vtest.avi' 
    process_video(video_source)