# ComfyUI Workflows

Place ComfyUI workflow JSON templates here.

These are used by the video generation module to structure API calls to Replicate
or a local ComfyUI instance.

## Naming Convention

`{style}_{resolution}_{type}.json`

Example: `cinematic_1280x720_txt2vid.json`

## Usage

The `engine/video.py` module loads these templates and injects scene-specific
prompts, seeds, and parameters before sending to the generation API.
