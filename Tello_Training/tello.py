from djitellopy import Tello
import cv2
import time

def main():
    tello = Tello()
    tello.connect()
    print(f"Battery: {tello.get_battery()}%")

    # Start video stream
    tello.streamon()
    frame_read = tello.get_frame_read()
    time.sleep(1)

    ## Takeoff
    #tello.takeoff()
    #time.sleep(2)

    ## Simple flight: up
    #tello.move_up(30)
    #time.sleep(1)

    # Capture one frame
    while frame_read.frame is None:
        time.sleep(0.1)
    frame = frame_read.frame

    # Save the image
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    cv2.imwrite("tello.png", rgb)
    print("Saved tello.png")
    tello.streamoff()

    # Land
    #tello.land()
    #time.sleep(1)
    tello.end()

if __name__ == "__main__":
    main()

