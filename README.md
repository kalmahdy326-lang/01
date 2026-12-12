# OH, FUCK HIM THEN! — animation workspace

A free, reproducible production workspace for the pub-conversation comedy-rock video.

## Current status

This repository contains a first-pass **visual animatic generator**. It creates an MP4 storyboard from the seven established visual beats. It is an animatic, not the finished character animation, final edit, or audio mix.

## Free production approach

- **GitHub** stores the script, scene data, source code, and build workflow.
- **Python + Pillow** draw the storyboard frames.
- **FFmpeg** encodes the frames into MP4.
- **GitHub Actions** runs the build and publishes the MP4 as a downloadable workflow artifact.

No paid animation service is required. GitHub Actions and artifact retention have usage limits, so the workflow is deliberately lightweight.

## Build the animatic

1. Open the **Actions** tab.
2. Select **Render pub-song animatic**.
3. Choose **Run workflow** on `main`.
4. When it finishes, open the run and download the `pub-song-animatic` artifact.

The workflow also runs when files under `scenes/` or `tools/` change.

## Project structure

- `scenes/scene_manifest.json`: scene order, visual beats, and timing.
- `script/lyrics.md`: location for the approved full lyric/dialogue script.
- `tools/render_animatic.py`: local/CI storyboard renderer.
- `.github/workflows/render.yml`: automated MP4 build.

## Remaining production input

The complete approved lyric/dialogue draft is not embedded yet. Add it to `script/lyrics.md` before building timed dialogue captions, lip-sync, or final audio synchronisation. The initial render is a visual storyboard with scene labels and beats.

## Local build

Requirements: Python 3, Pillow, and FFmpeg.

```bash
python -m pip install pillow
python tools/render_animatic.py
```

Output: `output/oh-fuck-him-then-animatic.mp4`.
