# HandVision

**Interactive ASL alphabet recognition and learning games**

![Python](https://img.shields.io/badge/Python-3.9-blue) ![Flask](https://img.shields.io/badge/Flask-web_app-black)

HandVision is an educational computer-vision project that uses webcam-based hand gesture classification to make practicing the American Sign Language alphabet interactive. The team photographed its own training gestures and trained a classifier using [Google Teachable Machine](https://teachablemachine.withgoogle.com/).

## Features
- Webcam-based alphabet recognition.
- Guess the Letter and Spelling minigames.
- Local score tracking and leaderboard.
- Shared camera management and a gesture image collection utility.

## Architecture
Webcam → OpenCV / MediaPipe / cvzone → cropped and padded hand image → TensorFlow/Keras classifier → Flask game interface.

## Getting started
Use Python 3.9 as the recommended baseline (Python 3.11 compatibility has not been tested here).
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python RunAll.py
```
Open http://127.0.0.1:5001. A webcam is required.

**Model assets:** the current repository snapshot does not contain the required `Model/keras_model.h5` and `Model/labels.txt`. Supply the original trained model and matching labels before starting. The collection script is available in `DataCollection.py`.

## Limitations
This is a local educational prototype, not a general ASL translator. Static image classification does not adequately capture motion-dependent signs such as J and Z. Accuracy depends on training data, lighting and camera positioning. The Flask debug server is for local development only.

## License
MIT, subject to separate rights for third-party assets and model/training data.

## Model restoration update
The alphabet labels are now included at `Model/labels.txt`. Place the original binary `keras_model.h5` alongside them before running the application. The model binary has not yet been committed.

## Model availability and licensing
The trained `Model/keras_model.h5` and original training dataset are proprietary and are not distributed with this repository. The MIT license applies to the published application source, not these assets. To run inference, supply an authorized compatible model with 26 output classes in the order specified by `Model/labels.txt`.
