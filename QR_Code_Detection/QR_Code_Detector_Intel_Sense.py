import pyrealsense2 as rs
import numpy as np
import cv2
from pyzbar.pyzbar import decode

pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
pipeline.start(config)
align = rs.align(rs.stream.color)

print("Camera started! Press Ctrl+C to exit")

frame_counter = 0

try:
    while True:
        frames = pipeline.wait_for_frames()
        frames = align.process(frames)
        color_frame = frames.get_color_frame()
        depth_frame = frames.get_depth_frame()
        if not color_frame or not depth_frame:
            continue

        image = np.asanyarray(color_frame.get_data())
        h, w = image.shape[:2]
        cam_center_x = w // 2
        cam_center_y = h // 2
        frame_counter += 1

        # White cross at the center
        cv2.drawMarker(image, (cam_center_x, cam_center_y),
                       (255, 255, 255), cv2.MARKER_CROSS, 20, 2)

        # Preprocessing to improve detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        gray = cv2.convertScaleAbs(gray, alpha=1.5, beta=10)

        # QR code detection
        qr_codes = decode(gray)

        detected_tags = []

        for qr in qr_codes:
            # QR code content
            content = qr.data.decode('utf-8').strip()

            # Position and size
            x, y, width, height = qr.rect
            tag_center_x = x + width // 2
            tag_center_y = y + height // 2

            # Draw green bounding box
            cv2.rectangle(image, (x, y),
                         (x + width, y + height),
                         (0, 255, 0), 2)

            # Red point at center
            cv2.circle(image, (tag_center_x, tag_center_y),
                      5, (0, 0, 255), -1)

            # LiDAR distance
            dist_lidar_m = depth_frame.get_distance(
                tag_center_x, tag_center_y)
            dist_lidar_cm = dist_lidar_m * 100

            # Distance based on QR code size
            # The QR code is 5cm per side
            real_size_cm = 5.0
            intrinsics = color_frame.profile.as_video_stream_profile().intrinsics
            focal_length = intrinsics.fx
            size_pixels = (width + height) / 2
            dist_qr_cm = (real_size_cm * focal_length) / size_pixels

            if dist_lidar_cm > 0:
                diff_cm = abs(dist_qr_cm - dist_lidar_cm)
                status = "OK" if diff_cm < 5 else "DIFF"
            else:
                status = "?"

            # Translations
            delta_x = tag_center_x - cam_center_x
            delta_y = tag_center_y - cam_center_y
            pixels_per_cm = size_pixels / real_size_cm
            delta_x_cm = delta_x / pixels_per_cm
            delta_y_cm = delta_y / pixels_per_cm

            if abs(delta_x_cm) > 0.5:
                if delta_x > 0:
                    dir_h = f"RIGHT({abs(delta_x_cm):.1f}cm)"
                    color_h = (0, 165, 255)
                else:
                    dir_h = f"LEFT({abs(delta_x_cm):.1f}cm)"
                    color_h = (255, 0, 0)
            else:
                dir_h = "CENTER H"
                color_h = (0, 255, 0)

            if abs(delta_y_cm) > 0.5:
                if delta_y < 0:
                    dir_v = f"FRONT({abs(delta_y_cm):.1f}cm)"
                    color_v = (0, 255, 255)
                else:
                    dir_v = f"DOWN({abs(delta_y_cm):.1f}cm)"
                    color_v = (255, 0, 255)
            else:
                dir_v = "CENTER V"
                color_v = (0, 255, 0)

            # Translation arrows
            cv2.arrowedLine(image,
                           (cam_center_x, cam_center_y),
                           (tag_center_x, cam_center_y),
                           color_h, 2)
            cv2.arrowedLine(image,
                           (tag_center_x, cam_center_y),
                           (tag_center_x, tag_center_y),
                           color_v, 2)

            # QR code label
            cv2.putText(image, f"QR: {content}",
                       (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                       (0, 255, 0), 2)

            info_y = max(tag_center_y - 70, 40)
            cv2.putText(image, dir_h,
                       (tag_center_x + 10, info_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                       color_h, 2)
            cv2.putText(image, dir_v,
                       (tag_center_x + 10, info_y + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                       color_v, 2)
            cv2.putText(image, f"QR:{dist_qr_cm:.1f}cm",
                       (tag_center_x + 10, info_y + 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                       (255, 255, 255), 2)
            cv2.putText(image, f"LiDAR:{dist_lidar_cm:.1f}cm {status}",
                       (tag_center_x + 10, info_y + 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                       (255, 255, 0), 2)

            detected_tags.append(content)

        # Info banner
        cv2.rectangle(image, (0, 0), (w, 35), (0, 0, 0), -1)
        if detected_tags:
            text = f"{len(detected_tags)} QR DETECTED: "
            text += ", ".join(detected_tags)
            cv2.putText(image, text, (10, 24),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                       (0, 255, 0), 2)
        else:
            cv2.putText(image, "NO QR DETECTED", (10, 24),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                       (0, 0, 255), 2)

        cv2.putText(image, f"Frame:{frame_counter}",
                   (w - 130, h - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                   (128, 128, 128), 1)

        cv2.imshow("QR Code Detection - L515", image)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == ord('Q'):
            break

except KeyboardInterrupt:
    pass

finally:
    pipeline.stop()
    cv2.destroyAllWindows()
    print("Camera stopped.")