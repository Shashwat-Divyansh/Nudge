# Nudge

Nudge is something I'm building to stop myself from slouching while I'm sat at my laptop for hours. Right now it's a Python script that opens my webcam, tracks my pose with MediaPipe, and tells me live whether I'm sitting up straight or slouching.

## What it does right now

- Opens the webcam and tracks body landmarks using MediaPipe's pose model
- Looks at where the nose sits relative to the shoulders to figure out if I'm slouching
- Shows "Good posture" or "Slouching" right on the video feed, with the skeleton and a border changing color (green for good, red for slouching)

## How the detection works, short version

It measures the gap between the nose and the line across the shoulders, then divides that by the shoulder width so it doesn't matter how close or far I'm sitting from the camera. When I slouch, my head drops toward my shoulders and that number shrinks. If it drops below a threshold, it flags "Slouching."

## Running it

```
python3 -m venv venv
source venv/bin/activate
pip install opencv-contrib-python mediapipe
python posture_test.py
```

Press `q` to quit.

## Heads up

The threshold (`SLOUCH_THRESHOLD` near the top of `posture_test.py`) is hand-tuned, not automatic. Everyone's webcam angle and seating distance is different, so you'll probably need to adjust it yourself — sit up straight, then slouch on purpose, and watch the ratio printed on screen to figure out where to set the cutoff.

## What's not built yet

This is early. No smoothing between frames yet, so it can flicker between the two states. No auto-calibration step either — right now you tune the threshold by hand instead of the script learning your baseline. And it mainly catches head-drop, not every kind of bad posture (rounded shoulders with a level head might slip through). Planning to work on those next, plus maybe a notification when I've been slouching too long.
