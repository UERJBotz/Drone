import pyrealsense2 as rs
import numpy as np
import cv2
from pyzbar.pyzbar import decode
import time

pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)

spatial = rs.spatial_filter()
hole_filling = rs.hole_filling_filter()

pipeline.start(config)
align = rs.align(rs.stream.color)

print("Camera started! Press Ctrl+C to exit")

frame_counter = 0
last_seen_time = 0

# FILTRO TEMPORAL 
alpha = 0.7
prev_point = None  # Filtra posição completa (X,Y,Z)

last_decode_time = 0
decode_interval = 0.05  # 50 ms (~20 Hz)

def get_depth_mean(depth_frame, x, y, k=2):
    vals = []
    for dx in range(-k, k+1):
        for dy in range(-k, k+1):
            px = x + dx
            py = y + dy
            if 0 <= px < 640 and 0 <= py < 480:
                d = depth_frame.get_distance(px, py)
                if d > 0:
                    vals.append(d)
    return np.mean(vals) if vals else 0

try:
    while True:
        frames = pipeline.wait_for_frames()
        frames = align.process(frames)

        depth_frame = frames.get_depth_frame()
        depth_frame = hole_filling.process(depth_frame)
        depth_frame = spatial.process(depth_frame)

        color_frame = frames.get_color_frame()

        if not color_frame or not depth_frame:
            continue

        image = np.asanyarray(color_frame.get_data())
        h, w = image.shape[:2]
        cam_center_x = w // 2
        cam_center_y = h // 2
        frame_counter += 1

        cv2.drawMarker(image, (cam_center_x, cam_center_y),
                       (255, 255, 255), cv2.MARKER_CROSS, 20, 2)

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        gray = cv2.convertScaleAbs(gray, alpha=1.5, beta=10)

        # THROTTLE DE DETECÇÃO
        # Evita rodar pyzbar a cada frame → reduz carga sem perder FPS da câmera
        if time.time() - last_decode_time > decode_interval:
            qr_codes = decode(gray)
            last_decode_time = time.time()
        else:
            qr_codes = []

        detected_tags = []

        if qr_codes:
            # Escolhe o maior QR 
            qr = max(qr_codes, key=lambda q: q.rect[2] * q.rect[3])

            content = qr.data.decode('utf-8').strip()
            x, y, width, height = qr.rect

            if width < 5 or height < 5:
                continue

            tag_center_x = x + width // 2
            tag_center_y = y + height // 2

            # CLAMP DE COORDENADAS
            # Garante que o ponto esteja dentro da imagem -> evita erro no depth
            tag_center_x = np.clip(tag_center_x, 0, w - 1)
            tag_center_y = np.clip(tag_center_y, 0, h - 1)

            dist_lidar_m = get_depth_mean(depth_frame, tag_center_x, tag_center_y)

            if dist_lidar_m > 0:
                last_seen_time = time.time()

                # PROJEÇÃO 3D REAL
                depth_intrin = depth_frame.profile.as_video_stream_profile().intrinsics
                point = rs.rs2_deproject_pixel_to_point(
                    depth_intrin,
                    [tag_center_x, tag_center_y],
                    dist_lidar_m
                )

                point = np.array(point)

                # FILTRO TEMPORAL DE POSIÇÃO (X,Y,Z)
                # Suaviza movimento → evita jitter (variação brusca do ping) no controle
                if prev_point is None:
                    prev_point = point
                else:
                    prev_point = alpha * prev_point + (1 - alpha) * point

                X, Y, Z = prev_point

                # DEADBAND (zona morta)
                # Ignora pequenas variações → evita micro-movimentos do drone
                if abs(X) < 0.02:
                    X = 0
                if abs(Y) < 0.02:
                    Y = 0

                dir_h = f"X: {X*100:.1f}cm"
                dir_v = f"Y: {Y*100:.1f}cm"
                dir_z = f"Z: {Z*100:.1f}cm"

                # Desenho
                cv2.rectangle(image, (x, y),
                              (x + width, y + height),
                              (0, 255, 0), 2)

                cv2.circle(image, (tag_center_x, tag_center_y),
                           5, (0, 0, 255), -1)

                cv2.arrowedLine(image,
                                (cam_center_x, cam_center_y),
                                (tag_center_x, tag_center_y),
                                (0, 255, 255), 2)

                cv2.putText(image, f"QR: {content}",
                            (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                            (0, 255, 0), 2)

                info_y = max(tag_center_y - 60, 40)

                cv2.putText(image, dir_h,
                            (tag_center_x + 10, info_y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (255, 0, 0), 2)

                cv2.putText(image, dir_v,
                            (tag_center_x + 10, info_y + 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (0, 255, 0), 2)

                cv2.putText(image, dir_z,
                            (tag_center_x + 10, info_y + 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (255, 255, 0), 2)

                detected_tags.append(content)

        # Timeout de perda de alvo
        if time.time() - last_seen_time > 1:
            cv2.putText(image, "TARGET LOST",
                        (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (0, 0, 255), 2)

        # Banner
        cv2.rectangle(image, (0, 0), (w, 35), (0, 0, 0), -1)

        if detected_tags:
            text = f"{len(detected_tags)} QR DETECTED: " + ", ".join(detected_tags)
            cv2.putText(image, text, (10, 24),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (0, 255, 0), 2)
        else:
            cv2.putText(image, "NO QR DETECTED",
                        (10, 24),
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