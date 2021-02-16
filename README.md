# VSE IO
:warning:**Currently in alpha testing!**

This addon imports and exports editing files using the [OpenTimelineIO](https://opentimelineio.readthedocs.io/en/latest/index.html) python module.

**Works only from Blender 2.92.**

## How to
First of all, you must install the `opentimelineio` module into Blender's python.

### Installation
#### Win
- Open your Blender version folder
- Go to `2.92 > python > bin`
- In the URL bar, click and type `cmd`
- Run `python.exe -m pip install opentimelineio`

#### Mac
- Right click on your Blender package
- "Show Package Contents"
- Go to `Ressources > 2.92 > python`
- Right click on `bin` folder
- Open terminal window to the folder
- Run `python3.7m -m pip install opentimelineio`

#### Linux
- Open your Blender version folder
- Go to `2.92 > python > bin`
- Open a terminal to this directory
- Run `python3.7m -m pip install opentimelineio`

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

Addon sponsored by Superprod Studio