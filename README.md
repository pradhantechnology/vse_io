# Blender VSE IO
:warning:**Currently in alpha testing!**
**Feedbacks are more than welcome**

This addon imports and exports editing files into Blender's Sequencer using the [OpenTimelineIO](https://opentimelineio.readthedocs.io/en/latest/index.html) python module.

**Works only from [Blender 2.92](https://builder.blender.org/download/).**

## How to
First of all, you must install the `opentimelineio` module into Blender's python.

### Setup
#### Win
1. Open your Blender version folder
1. Go to `2.92 > python > bin`
1. In the URL bar, click and type `cmd`
1. Run `python.exe -m pip install opentimelineio`

:warning: The current OTIO module doesn't work properly on Windows, you can install directly from the repo: `python.exe -m pip install git+https://github.com/PixarAnimationStudios/OpenTimelineIO.git`.
Make sure you have a recent version of [CMake](https://cmake.org/download/).

#### Mac
1. Right click on your Blender package
1. "Show Package Contents"
1. Go to `Ressources > 2.92 > python`
1. Right click on `bin` folder
1. Open terminal window to the folder
1. Run `python3.7m -m pip install opentimelineio`

#### Linux
1. Open your Blender version folder
1. Go to `2.92 > python > bin`
1. Open a terminal to this directory
1. Run `python3.7m -m pip install opentimelineio`

### Installation
Install it as an usual addon:
1. Download the code as a `zip`
1. Open Blender
1. Open the `Preferences`
1. Go to `Add-ons`
1. Click on `Install...`
1. Find the add-on on your disk
1. Enable it
1. Enjoy

### Usage
#### Import
You can find the import operator in `File > Import > Timeline`.

#### Export
You can find the export operator in `File > Export > Timeline`.

##### Settings
- Timeline format: You can choose the format to export your editing.
    
    **Known issue: the extension of the picked format is appended instead of being modified.
    That's because of: https://developer.blender.org/T85688.
    Let's see how it goes**

### Contribute
You can contribute by proposing MRs on `master` or by opening issues.

Add-on sponsored by Superprod Studio