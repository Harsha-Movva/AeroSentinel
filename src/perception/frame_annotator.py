
from pathlib import Path

import cv2


def annotate_frame(
    image_path: str,
    detections: list[dict],
    output_path: str | None = None
) -> str:

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Frame image not found: {image_path}"
        )

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError(
            f"Could not read image: {image_path}"
        )

    for detection in detections:

        bbox = detection.get("bbox")

        if not bbox or len(bbox) != 4:
            continue

        x1, y1, x2, y2 = map(int, bbox)

        label = detection.get("label", "object")
        confidence = detection.get("confidence", 0.0)
        track_id = detection.get("track_id")

        # Draw bounding box
        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        # Build detection label
        label_text = (
            f"{label} | ID:{track_id if track_id is not None else '-'} "
            f"| {confidence:.2f}"
        )

        # Calculate text size
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        thickness = 1

        (text_width, text_height), baseline = cv2.getTextSize(
            label_text,
            font,
            font_scale,
            thickness
        )

        # Keep label background within image bounds
        label_y = max(y1, text_height + baseline + 5)

        cv2.rectangle(
            image,
            (x1, label_y - text_height - baseline - 5),
            (x1 + text_width + 5, label_y),
            (0, 255, 0),
            -1
        )

        cv2.putText(
            image,
            label_text,
            (x1 + 2, label_y - baseline - 2),
            font,
            font_scale,
            (0, 0, 0),
            thickness,
            cv2.LINE_AA
        )

    # Save annotated copy
    if output_path is None:

        output_path = str(
            image_path.parent / f"annotated_{image_path.name}"
        )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    success = cv2.imwrite(str(output_path), image)

    if not success:
        raise RuntimeError(
            f"Could not save annotated frame: {output_path}"
        )

    return str(output_path.resolve())
