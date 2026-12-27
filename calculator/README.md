# Calculator

An original graphing and algebra calculator, written from scratch.

## Run it

Needs Python 3.9 or newer.

```bash
pip install -r requirements.txt
python server.py
```

Then open http://127.0.0.1:8321 in a browser.

## Test it

```bash
python -m unittest discover tests
```

## Layout

- `calc/` - the math engine, with no screen code, so it can move to a device
- `web/` - the screen
- `server.py` - connects the two, on this computer only

## Stages

1. Math engine, steps and 2D graphing (first version, here)
2. Math shown as written on paper, sliders, several graphs, history that is saved
3. Matrices, statistics, spreadsheet
4. 3D graphing, geometry, Python scripts
5. Desktop app, then handheld hardware
