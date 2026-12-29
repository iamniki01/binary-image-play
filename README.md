# Binary Portrait Studio

Transform photographs into animated terminal portraits using binary digits, ASCII characters, hexadecimal symbols, Unicode blocks and colourful character rendering.

Binary Portrait Studio uses Python, OpenCV, NumPy and MediaPipe Face Landmarker to detect faces, approximate facial expressions and render portraits directly inside your terminal.

## Features

- **Universal image input:** Supports common image formats, including PNG, JPEG and BMP.
- **Automatic face detection:** Uses MediaPipe Face Landmarker.
- **Facial expression effects:** Neutral, smile, big smile, left wink, right wink, surprised and automatic expression cycling.
- **Configurable character rendering:** Binary, decimal digits, hexadecimal, ASCII, symbols and block characters.
- **Multiple colour palettes:** Matrix green, amber, cyan, blue, red, purple, rainbow, grayscale and more.
- **Adjustable resolution:** Configure terminal portrait width.
- **Adjustable animation speed:** Control frame delay.
- **Brightness inversion:** Reverse the character brightness mapping.
- **Live terminal output:** No intermediate image files required.

## Architecture

```text
                    Input Photograph
                           |
                           v
                  OpenCV Image Loader
                           |
                           v
                MediaPipe Face Landmarker
                           |
                           v
                    Facial Landmarks
                           |
                           v
                  Face Crop Processor
                           |
                           v
                  Expression Engine
                           |
                +----------+----------+
                |          |          |
              Smile      Wink      Surprise
                |          |          |
                +----------+----------+
                           |
                           v
                  Character Renderer
                           |
                +----------+----------+
                |                     |
           Character Set         Colour Engine
                |                     |
                +----------+----------+
                           |
                           v
                  Terminal Renderer
                           |
                           v
                  Animated Portrait
```

## Requirements

- Python 3.14
- Linux, macOS or Windows
- ANSI true-colour compatible terminal for colour rendering
- Internet connection for initial face model download

### Dependencies

- MediaPipe 1.5.0
- NumPy
- OpenCV

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd binary-portrait
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

### requirements.txt

```text
mediapipe==1.5.0
numpy
opencv-python
```

## Project Structure

```text
binary-portrait/
│
├── binary.py
├── requirements.txt
├── README.md
├── face_landmarker.task
│
├── _test_imgs/
│   ├── portrait.jpg
│   └── portrait.png
│
└── .venv/
```

The `face_landmarker.task` model is downloaded automatically during the first execution if it is not already present.

## Usage

Basic execution:

```bash
python binary.py "/path/to/portrait.jpg"
```

Example:

```bash
python binary.py \
"/home/nikhil/projects/binary-portrait/_test_imgs/Screenshot 2026-06-30 111202.png"
```

## Character Rendering Modes

Choose a character set using `--charset`.

| Mode | Command | Characters |
|---|---|---|
| Binary | `binary` | `01` |
| Decimal | `digits` | `0123456789` |
| Hexadecimal | `hex` | `0123456789ABCDEF` |
| ASCII | `ascii` | `.:-=+*#%@` |
| Blocks | `blocks` | `░▒▓█` |
| Matrix | `matrix` | `01` |
| Symbols | `symbols` | `.,:;!+*#%@` |

Examples:

```bash
python binary.py portrait.jpg --charset binary
python binary.py portrait.jpg --charset digits
python binary.py portrait.jpg --charset hex
python binary.py portrait.jpg --charset ascii
python binary.py portrait.jpg --charset blocks
python binary.py portrait.jpg --charset symbols
```

The character sets are ordered from darker to brighter tones.

## Colour Palettes

Configure colour rendering with `--palette`.

| Palette | Description |
|---|---|
| `gray` | Grayscale |
| `green` | Green monochrome |
| `matrix` | Matrix-style green |
| `amber` | Amber terminal |
| `cyan` | Cyan cyberpunk |
| `blue` | Blue monochrome |
| `red` | Red monochrome |
| `purple` | Purple monochrome |
| `rainbow` | Rainbow colour |
| `white` | White characters |
| `none` | No ANSI colour |

Examples:

```bash
python binary.py portrait.jpg --charset binary --palette matrix
python binary.py portrait.jpg --charset ascii --palette rainbow
python binary.py portrait.jpg --charset hex --palette amber
python binary.py portrait.jpg --charset blocks --palette cyan
```

## Facial Expressions

Use `--expression` to select an expression.

| Expression | Description |
|---|---|
| `neutral` | Original photograph |
| `smile` | Smile effect |
| `big_smile` | Stronger smile effect |
| `wink_left` | Left-eye wink |
| `wink_right` | Right-eye wink |
| `both_wink` | Both eyes closed |
| `smile_wink` | Smile with left wink |
| `surprised` | Surprised mouth effect |
| `auto` | Automatic expression sequence |

Examples:

```bash
python binary.py portrait.jpg --expression smile

python binary.py portrait.jpg --expression big_smile

python binary.py portrait.jpg --expression wink_left

python binary.py portrait.jpg --expression wink_right

python binary.py portrait.jpg --expression surprised

python binary.py portrait.jpg --expression auto
```

**Note:** Expression effects currently use image inpainting and facial overlays. They are approximations rather than photorealistic facial reenactment.

## Resolution and Animation Speed

Use `--width` to configure the portrait width.

```bash
python binary.py portrait.jpg --width 100
python binary.py portrait.jpg --width 160
python binary.py portrait.jpg --width 180
python binary.py portrait.jpg --width 220
```

Higher resolution preserves more facial detail but requires a wider terminal.

Use `--delay` to configure animation timing:

```bash
python binary.py portrait.jpg --delay 0.15
python binary.py portrait.jpg --delay 0.25
python binary.py portrait.jpg --delay 0.50
```

Smaller values produce faster animation.

## Expression Intensity

Use `--intensity` to control expression effect strength.

```bash
python binary.py portrait.jpg --expression wink_left --intensity 1.0

python binary.py portrait.jpg --expression wink_left --intensity 1.5

python binary.py portrait.jpg --expression big_smile --intensity 1.8
```

Supported range: `0.1` to `2.0`.

## Invert Rendering

Reverse brightness-to-character mapping:

```bash
python binary.py portrait.jpg --invert
```

## Combined Examples

### Matrix Binary Portrait

```bash
python binary.py portrait.jpg \
    --charset binary \
    --palette matrix \
    --expression auto \
    --width 180 \
    --delay 0.3 \
    --intensity 1.5
```

### Colourful ASCII Portrait

```bash
python binary.py portrait.jpg \
    --charset ascii \
    --palette rainbow \
    --width 180
```

### High-Resolution Hexadecimal Portrait

```bash
python binary.py portrait.jpg \
    --charset hex \
    --palette cyan \
    --width 220
```

### Monochrome Binary Portrait

```bash
python binary.py portrait.jpg \
    --charset binary \
    --palette gray \
    --width 180 \
    --expression auto
```

## Command-Line Reference

| Argument | Default | Description |
|---|---|---|
| `image` | Required | Input photograph |
| `--width` | 160 | Terminal portrait width |
| `--delay` | 0.25 | Animation frame delay |
| `--charset` | binary | Character rendering mode |
| `--palette` | gray | Colour palette |
| `--expression` | auto | Expression mode |
| `--intensity` | 1.0 | Expression intensity |
| `--invert` | False | Reverse brightness mapping |

Stop animation using:

```text
CTRL + C
```

## Technical Implementation

### Face Detection

MediaPipe Face Landmarker detects facial landmarks from the input photograph.

### Face Cropping

OpenCV extracts the detected face region and transforms facial landmarks into crop-relative coordinates.

### Expression Processing

The expression engine applies image processing operations to approximate facial changes.

Current processing includes:

- Facial landmark localisation.
- Eye region identification.
- Eye-region inpainting.
- Closed-eyelid drawing.
- Mouth-region inpainting.
- Smile and surprised-mouth overlays.

### Character Rendering

The renderer converts image brightness into a selected character set.

Each pixel is mapped to a character based on its intensity.

### Colour Rendering

ANSI 24-bit true-colour escape sequences provide per-character RGB colouring.

### Terminal Animation

The terminal is refreshed using ANSI cursor positioning and screen-control sequences.

## Troubleshooting

### MediaPipe has no `solutions` attribute

This project uses the MediaPipe Tasks API rather than the legacy `mp.solutions.face_mesh` API.

Use:

```python
from mediapipe.tasks.python import vision
```

### Missing libGLESv2.so.2

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y libgles2 libegl1 libgl1
```

### No face detected

Try:

- A front-facing photograph.
- Better lighting.
- A higher-resolution photograph.
- A photograph with one clearly visible face.

### Portrait looks distorted

Try adjusting:

- Terminal font size.
- Character width.
- Image crop.
- Terminal window dimensions.

### Colours are not displayed

Use a terminal supporting ANSI 24-bit true colour.

## Current Limitations

- One face is processed per photograph.
- Expression generation is approximate.
- Some character sets require Unicode-compatible terminal fonts.
- Terminal width limits maximum practical resolution.
- The current implementation uses a static input photograph rather than continuous webcam tracking.

## Roadmap

### Rendering Engine

- [ ] Interactive character-set configuration.
- [ ] Custom user-defined character sets.
- [ ] More Unicode character sets.
- [ ] Improved colour interpolation.
- [ ] Adaptive terminal resolution.
- [ ] Dithering configuration.
- [ ] Improved image contrast and edge preservation.

### Expression Engine

- [ ] Realistic smile deformation.
- [ ] Natural eye blinking.
- [ ] Improved left and right wink.
- [ ] Cheek deformation.
- [ ] Eye and eyebrow animation.
- [ ] Smooth expression transitions.
- [ ] Facial reenactment support.

### User Interface

- [ ] Interactive terminal configuration.
- [ ] Keyboard-controlled rendering.
- [ ] Live palette switching.
- [ ] Live resolution adjustment.
- [ ] Expression selection without restarting.
- [ ] Configuration profiles.

### Additional Features

- [ ] Multiple-face support.
- [ ] Webcam input.
- [ ] Video input.
- [ ] Animated GIF export.
- [ ] Terminal screenshot export.
- [ ] Custom colour gradients.

## License

MIT License.

## Acknowledgements

- [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker)
- [OpenCV](https://opencv.org/)
- [NumPy](https://numpy.org/)

---

**Binary Portrait Studio**

*Every pixel tells a story. Every digit builds a face.*