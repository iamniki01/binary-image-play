
#!/usr/bin/env python3

import argparse
import sys
import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# ============================================================
# MODEL
# ============================================================

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "face_landmarker/face_landmarker/float16/1/"
    "face_landmarker.task"
)

MODEL_PATH = Path(__file__).parent / "face_landmarker.task"


# ============================================================
# CHARACTER SETS
# ============================================================

CHARSETS = {
    "binary": "01",
    "digits": "0123456789",
    "hex": "0123456789ABCDEF",
    "ascii": " .:-=+*#%@",
    "blocks": " ░▒▓█",
    "matrix": " 01",
    "symbols": " .,:;!+*#%@",
    "custom": " .:-=+*#%@",
}

# Character order: darkest to brightest.
# Change the strings above to experiment.


# ============================================================
# COLOUR PALETTES
# ============================================================

PALETTES = {
    "gray": "gray",
    "green": "green",
    "matrix": "matrix",
    "amber": "amber",
    "cyan": "cyan",
    "blue": "blue",
    "red": "red",
    "purple": "purple",
    "rainbow": "rainbow",
    "white": "white",
    "none": "none",
}


def colorize(value, palette, x=0, y=0):

    value = int(np.clip(value, 0, 255))

    if palette == "none":
        return ""

    if palette == "gray":
        r = g = b = value

    elif palette == "green":
        r = int(value * 0.12)
        g = value
        b = int(value * 0.25)

    elif palette == "matrix":
        r = 0
        g = value
        b = int(value * 0.08)

    elif palette == "amber":
        r = value
        g = int(value * 0.65)
        b = int(value * 0.08)

    elif palette == "cyan":
        r = int(value * 0.08)
        g = int(value * 0.85)
        b = value

    elif palette == "blue":
        r = int(value * 0.15)
        g = int(value * 0.35)
        b = value

    elif palette == "red":
        r = value
        g = int(value * 0.12)
        b = int(value * 0.12)

    elif palette == "purple":
        r = value
        g = int(value * 0.25)
        b = value

    elif palette == "rainbow":
        hue = int((x * 3 + y * 2) % 180)
        hsv = np.uint8([[[hue, 255, value]]])
        rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)[0, 0]
        r, g, b = map(int, rgb)

    elif palette == "white":
        r = g = b = 255

    else:
        r = g = b = value

    return f"\033[38;2;{r};{g};{b}m"


# ============================================================
# MODEL DOWNLOAD
# ============================================================

def download_model():

    if MODEL_PATH.exists():
        return

    print("Downloading face landmark model...")

    urllib.request.urlretrieve(
        MODEL_URL,
        str(MODEL_PATH)
    )

    print("Model ready.")


# ============================================================
# FACE DETECTION
# ============================================================

def detect_face(image):

    rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=np.ascontiguousarray(rgb)
    )

    options = vision.FaceLandmarkerOptions(
        base_options=python.BaseOptions(
            model_asset_path=str(MODEL_PATH)
        ),
        running_mode=vision.RunningMode.IMAGE,
        num_faces=1,
        output_face_blendshapes=True
    )

    with vision.FaceLandmarker.create_from_options(options) as detector:
        result = detector.detect(mp_image)

    if not result.face_landmarks:
        raise RuntimeError("No face detected.")

    return result.face_landmarks[0]


# ============================================================
# FACE CROP
# ============================================================

def crop_face(image, landmarks):

    h, w = image.shape[:2]

    xs = np.array([int(p.x * w) for p in landmarks])
    ys = np.array([int(p.y * h) for p in landmarks])

    x1, x2 = xs.min(), xs.max()
    y1, y2 = ys.min(), ys.max()

    fw = x2 - x1
    fh = y2 - y1

    px = int(fw * 0.25)
    py = int(fh * 0.25)

    x1 = max(0, x1 - px)
    y1 = max(0, y1 - py)
    x2 = min(w, x2 + px)
    y2 = min(h, y2 + py)

    face = image[y1:y2, x1:x2].copy()

    if face.size == 0:
        raise RuntimeError("Invalid face crop.")

    points = []

    for p in landmarks:

        class Point:
            pass

        q = Point()

        q.x = (p.x * w - x1) / face.shape[1]
        q.y = (p.y * h - y1) / face.shape[0]

        points.append(q)

    return face, points


# ============================================================
# LANDMARK HELPERS
# ============================================================

def pt(landmarks, index, w, h):

    p = landmarks[index]

    return int(p.x * w), int(p.y * h)


def bounds(landmarks, indices, w, h):

    points = [pt(landmarks, i, w, h) for i in indices]

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    return min(xs), min(ys), max(xs), max(ys)


LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


# ============================================================
# INPAINT REGION
# ============================================================

def erase_region(image, center, axes):

    mask = np.zeros(image.shape[:2], dtype=np.uint8)

    cv2.ellipse(
        mask,
        center,
        axes,
        0,
        0,
        360,
        255,
        -1
    )

    return cv2.inpaint(
        image,
        mask,
        5,
        cv2.INPAINT_TELEA
    )


# ============================================================
# WINK
# ============================================================

def wink(image, landmarks, side, intensity=1.0):

    h, w = image.shape[:2]

    indices = LEFT_EYE if side == "left" else RIGHT_EYE

    x1, y1, x2, y2 = bounds(
        landmarks, indices, w, h
    )

    ew = max(4, x2 - x1)
    eh = max(3, y2 - y1)

    center = (
        (x1 + x2) // 2,
        (y1 + y2) // 2
    )

    axes = (
        int(ew * (0.65 + 0.15 * intensity)),
        int(eh * (1.1 + 0.3 * intensity))
    )

    result = erase_region(image, center, axes)

    # Draw visible closed eyelid
    color = (35, 25, 20)
    thickness = max(2, int(ew * 0.045))

    cv2.ellipse(
        result,
        center,
        (int(ew * 0.48), max(2, int(eh * 0.13))),
        0,
        0,
        180,
        color,
        thickness,
        cv2.LINE_AA
    )

    # Small eyelid crease
    cv2.ellipse(
        result,
        (center[0], center[1] - int(eh * 0.2)),
        (int(ew * 0.35), max(2, int(eh * 0.12))),
        0,
        190,
        350,
        (75, 65, 55),
        1,
        cv2.LINE_AA
    )

    return result


# ============================================================
# SMILE
# ============================================================

def smile(image, landmarks, intensity=1.0):

    h, w = image.shape[:2]

    left = pt(landmarks, 61, w, h)
    right = pt(landmarks, 291, w, h)

    width = max(8, right[0] - left[0])

    center_x = (left[0] + right[0]) // 2
    center_y = (left[1] + right[1]) // 2

    # Cover original mouth before creating a new expression
    center = (center_x, center_y)

    result = erase_region(
        image,
        center,
        (
            int(width * 0.65),
            max(5, int(width * 0.28))
        )
    )

    drop = max(3, int(width * 0.15 * intensity))

    top = center_y - max(2, int(width * 0.04))
    bottom = center_y + drop

    # Teeth area
    teeth = np.array([
        [left[0], top],
        [right[0], top],
        [center_x + width // 3, bottom],
        [center_x - width // 3, bottom]
    ], dtype=np.int32)

    cv2.fillPoly(
        result,
        [teeth],
        (220, 220, 220)
    )

    # Smile outline
    curve = np.array([
        left,
        (
            center_x - width // 4,
            center_y + drop
        ),
        (
            center_x,
            center_y + drop + 2
        ),
        (
            center_x + width // 4,
            center_y + drop
        ),
        right
    ], dtype=np.int32)

    cv2.polylines(
        result,
        [curve],
        False,
        (25, 20, 20),
        max(2, int(width * 0.025)),
        cv2.LINE_AA
    )

    return result


# ============================================================
# SURPRISED EXPRESSION
# ============================================================

def surprised(image, landmarks):

    h, w = image.shape[:2]

    left = pt(landmarks, 61, w, h)
    right = pt(landmarks, 291, w, h)

    cx = (left[0] + right[0]) // 2
    cy = (left[1] + right[1]) // 2

    width = max(8, right[0] - left[0])

    result = erase_region(
        image,
        (cx, cy),
        (
            int(width * 0.42),
            int(width * 0.40)
        )
    )

    cv2.ellipse(
        result,
        (cx, cy),
        (
            max(3, int(width * 0.13)),
            max(4, int(width * 0.20))
        ),
        0,
        0,
        360,
        (30, 25, 25),
        -1,
        cv2.LINE_AA
    )

    return result


# ============================================================
# EXPRESSION ENGINE
# ============================================================

def expression_frame(image, landmarks, name, intensity=1.0):

    frame = image.copy()

    
def expression_frame(image, landmarks, name, intensity=1.0):

    # Always preserve the original mouth, nose,
    # cheeks, hair and facial texture.

    frame = image.copy()

    if name == "neutral":
        return frame

    # Only modify the eye region for a wink.
    if name == "wink_left":
        return wink(frame, landmarks, "left", intensity)

    if name == "wink_right":
        return wink(frame, landmarks, "right", intensity)

    if name == "both_wink":
        frame = wink(frame, landmarks, "left", intensity)
        frame = wink(frame, landmarks, "right", intensity)
        return frame

    # Smile modes currently preserve the original smile.
    # No artificial teeth or mouth drawing.
    if name in ("smile", "big_smile", "smile_wink"):
        return frame

    if name == "surprised":
        return frame

    return frame



# ============================================================
# CHARACTER RENDERER
# ============================================================

def render_characters(
    image,
    width,
    charset,
    palette,
    invert=False
):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    height = max(
        1,
        int(gray.shape[0] / gray.shape[1] * width * 0.50)
    )

    resized = cv2.resize(
        image,
        (width, height),
        interpolation=cv2.INTER_LANCZOS4
    )

    gray = cv2.cvtColor(
        resized,
        cv2.COLOR_BGR2GRAY
    )

    # Moderate contrast
    # Preserve original facial tonal variations
    gray = cv2.bilateralFilter(
        gray,
        d=5,
        sigmaColor=25,
        sigmaSpace=25
    )

    gray = cv2.convertScaleAbs(
        gray,
        alpha=1.05,
        beta=0
    )

    chars = CHARSETS[charset]

    output = []

    for y in range(height):

        line = []

        for x in range(width):

            brightness = int(gray[y, x])

            if invert:
                brightness = 255 - brightness

            index = int(
                brightness / 255 * (len(chars) - 1)
            )

            index = max(
                0,
                min(len(chars) - 1, index)
            )

            char = chars[index]

            line.append(
                colorize(
                    brightness,
                    palette,
                    x,
                    y
                ) + char
            )

        output.append(
            "".join(line) + "\033[0m"
        )

    return "\n".join(output)


# ============================================================
# TERMINAL
# ============================================================

def display(binary, frame, expression, charset, palette):

    sys.stdout.write("\033[H")

    sys.stdout.write("\033[1;36m")
    sys.stdout.write("BINARY PORTRAIT STUDIO")
    sys.stdout.write("\033[0m\n")

    sys.stdout.write(
        f"Frame: {frame:05d} | "
        f"Expression: {expression}\n"
    )

    sys.stdout.write(
        f"Charset: {charset} | Palette: {palette}\n\n"
    )

    sys.stdout.write(binary)

    sys.stdout.write("\033[0m\n")
    sys.stdout.write("\nCTRL+C to exit.\n")

    sys.stdout.flush()


# ============================================================
# MAIN
# ============================================================

def run(args):

    image_path = Path(args.image)

    if not image_path.is_file():
        raise FileNotFoundError(image_path)

    image = cv2.imread(str(image_path))

    if image is None:
        raise RuntimeError("Cannot load photograph.")

    print("Loading face model...")

    download_model()

    print("Detecting face...")

    landmarks = detect_face(image)

    print("Cropping face...")

    face, landmarks = crop_face(
        image,
        landmarks
    )

    print("Starting Binary Portrait Studio...")

    if args.expression == "auto":

        sequence = [
            "neutral",
            "smile",
            "big_smile",
            "wink_left",
            "smile",
            "wink_right",
            "smile",
            "surprised",
            "neutral",
            "both_wink",
        ]

    else:

        sequence = [args.expression]

    frame_number = 0

    sys.stdout.write("\033[2J\033[H\033[?25l")

    try:

        while True:

            for exp in sequence:

                frame = expression_frame(
                    face,
                    landmarks,
                    exp,
                    args.intensity
                )

                rendered = render_characters(
                    frame,
                    args.width,
                    args.charset,
                    args.palette,
                    args.invert
                )

                frame_number += 1

                display(
                    rendered,
                    frame_number,
                    exp,
                    args.charset,
                    args.palette
                )

                time.sleep(args.delay)

                if args.expression != "auto":
                    break

    except KeyboardInterrupt:
        pass

    finally:

        sys.stdout.write(
            "\033[0m\033[?25h\n"
        )

        print("Animation stopped.")


# ============================================================
# CLI
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Configurable Binary Portrait Studio"
    )

    parser.add_argument(
        "image",
        help="Input photograph"
    )

    parser.add_argument(
        "--width",
        type=int,
        default=160
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=0.25
    )

    parser.add_argument(
        "--charset",
        choices=list(CHARSETS.keys()),
        default="binary"
    )

    parser.add_argument(
        "--palette",
        choices=list(PALETTES.keys()),
        default="gray"
    )

    parser.add_argument(
        "--expression",
        choices=[
            "auto",
            "neutral",
            "smile",
            "big_smile",
            "wink_left",
            "wink_right",
            "both_wink",
            "smile_wink",
            "surprised",
        ],
        default="auto"
    )

    parser.add_argument(
        "--intensity",
        type=float,
        default=1.0
    )

    parser.add_argument(
        "--invert",
        action="store_true"
    )

    args = parser.parse_args()

    if args.width < 30:
        parser.error("Width must be at least 30.")

    if args.delay <= 0:
        parser.error("Delay must be positive.")

    if not 0.1 <= args.intensity <= 2.0:
        parser.error("Intensity must be between 0.1 and 2.0.")

    run(args)


if __name__ == "__main__":
    main()
