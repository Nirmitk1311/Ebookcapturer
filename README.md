# EbookCapturer

## Problem

Online ebook platforms (like McGraw-Hill Education) lock content behind DRM — you can read in the browser but can't download or print pages. Manually screenshotting hundreds of pages is tedious and error-prone, especially when the process gets interrupted.

## Approach

Automate the screen capture process using Python. The script takes a screenshot of each page, sends a keypress to turn to the next page, waits for it to load, and repeats. If the run is interrupted (Ctrl+C, crash, or fail-safe), it remembers where it left off by scanning the output folder for the highest saved page number — so the next run picks up exactly where it stopped.

## Solution

A single Python script (`capture.py`) that:

- Captures each ebook page as a numbered PNG (`page_001.png`, `page_002.png`, ...)
- Saves all images to an `ebook_pages/` folder next to the script
- Resumes automatically from the last saved page on restart
- Detects duplicate captures (page didn't turn) and stops to avoid saving wrong pages
- Supports both keyboard-based (`Right Arrow`, `Space`, `PageDown`) and click-based page turning
- Includes a `--calibrate` mode to record the exact click position for the reader
- Includes a `--count-pages` mode to auto-detect total page count and update the script

## Setup

### Requirements

- Python 3.8+
- [pyautogui](https://pyautogui.readthedocs.io/)

```bash
pip install pyautogui
```

### Configuration

Open `capture.py` and adjust these settings at the top:

| Setting | Description |
|---|---|
| `TOTAL_PAGES` | Total pages in your ebook (run `--count-pages` to auto-detect) |
| `DELAY_BETWEEN_PAGES` | Seconds to wait for each page to load (default: `2.0`) |
| `STARTUP_DELAY` | Seconds before capture starts, giving you time to switch windows (default: `5`) |
| `REGION` | Screen region to capture `(left, top, width, height)`, or `None` for full screen |
| `PAGE_TURN_KEY` | Key to press for next page: `"right"`, `"space"`, or `"pagedown"` |
| `READER_FOCUS_CLICK` | Coordinates of the book center, or `None` to use screen center |

### Usage

```bash
# Auto-detect page count (opens ebook at page 1 first)
python capture.py --count-pages

# Find the center of the book reader on screen
python capture.py --calibrate

# Start (or resume) capturing
python capture.py
```

Captured images are saved to `ebook_pages/` in the same folder as the script.

To stop at any time: press `Ctrl+C` in the terminal, or move your mouse to any screen corner.
On the next run, capture resumes from the next unsaved page automatically.
