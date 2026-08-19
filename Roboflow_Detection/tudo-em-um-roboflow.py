# https://app.roboflow.com/dronecbr/, dados de RobocupData
# Leia o README!!

import cv2
import dotenv
from inference import InferencePipeline

API_KEY = dotenv.api
VIDEO_URL = dotenv.url

WORKSPACE = "dronecbr"
WORKFLOW_ID = "detectar-classes"

INTERVALO_STATUS = 30
numero_frame = 0


def unwrap(value):
    while isinstance(value, list) and len(value) == 1:
        value = value[0]
    return value


def extrair_codigos(value):
    value = unwrap(value)

    if isinstance(value, dict):
        value = [value]

    if not isinstance(value, list):
        return []

    return [
        (
            str(item.get("type", "CODE")),
            str(item.get("data", "")).strip(),
        )
        for item in value
        if isinstance(item, dict) and str(item.get("data", "")).strip()
    ]


def my_sink(result, video_frame):
    global numero_frame

    imagem_workflow = unwrap(
        result.get("label_visualization_output")
    )

    if (
        imagem_workflow is not None
        and hasattr(imagem_workflow, "numpy_image")
    ):
        frame = imagem_workflow.numpy_image
    else:
        frame = video_frame.image

    qr_codes = extrair_codigos(
        result.get("qr_codes_output")
    )

    barcodes = extrair_codigos(
        result.get("barcodes_output")
    )

    cv2.imshow("Drone", frame)

    if numero_frame % INTERVALO_STATUS == 0:
        total = unwrap(
            result.get("property_definition_output")
        ) or 0

        contagens = unwrap(
            result.get("class_counts_output")
        ) or {}

        print(f"Total detectado: {total}")
        print(f"Por classe: {contagens}")
        print(f"QR codes: {qr_codes}")
        print(f"Códigos de barras: {barcodes}")
        print("-" * 50)

    numero_frame += 1

    if cv2.waitKey(1) & 0xFF == ord("q"):
        raise KeyboardInterrupt


pipeline = InferencePipeline.init_with_workflow(
    api_key=API_KEY,
    workspace_name=WORKSPACE,
    workflow_id=WORKFLOW_ID,
    video_reference=VIDEO_URL,
    image_input_name="image",
    max_fps=30,
    use_workflow_definition_cache=False,
    video_source_properties={
        "frame_width": 1920.0,
        "frame_height": 1080.0,
        "fps": 30.0,
    },
    on_prediction=my_sink,
)

try:
    pipeline.start()
    pipeline.join()
except KeyboardInterrupt:
    print("Encerrando!!")
finally:
    cv2.destroyAllWindows()