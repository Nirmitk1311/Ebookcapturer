import time
import pyautogui
import os
import sys
import io
import re

# 1. Create a folder to store the captured page images automatically
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ebook_pages")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 2. SETTINGS: Change these numbers to fit your needs
#    Run  python capture.py --count-pages  to auto-detect from your open ebook.
TOTAL_PAGES = 1500         # Auto-update with --count-pages
DELAY_BETWEEN_PAGES = 2.0   # Seconds to wait for the page to load
STARTUP_DELAY = 5           # Seconds to switch to the ebook before capture starts

# 3. SCREEN REGION: (left, top, width, height)
# Set to None to capture the entire monitor. Set to crop just the book page area.
REGION = None

# 4. PAGE TURNING — MHE Edge in fullscreen (F11) uses the Right Arrow key.
PAGE_TURN_METHOD = "key"            # "key" for MHE Edge fullscreen  |  "click" as fallback
PAGE_TURN_KEY = "right"             # "right", "space", or "pagedown"
FOCUS_BEFORE_TURN = True            # click the book area so the browser receives the keypress

# Optional: exact center of the book page (run: python capture.py --calibrate)
READER_FOCUS_CLICK = None           # e.g. (960, 540) — defaults to screen center if unset

# Click-based fallback (only if arrow keys stop working)
NEXT_PAGE_CLICK = None              # e.g. (1420, 620)

# Stop if the same page is captured twice in a row (page didn't advance)
STOP_ON_DUPLICATE = True


def saved_page_count():
    if not os.path.isdir(OUTPUT_DIR):
        return 0
    return len([f for f in os.listdir(OUTPUT_DIR) if f.lower().endswith(".png")])


def get_last_saved_page():
    """Return the highest page number already saved, or 0 if none."""
    if not os.path.isdir(OUTPUT_DIR):
        return 0
    numbers = []
    for f in os.listdir(OUTPUT_DIR):
        m = re.match(r"page_(\d+)\.png$", f, re.IGNORECASE)
        if m:
            numbers.append(int(m.group(1)))
    return max(numbers) if numbers else 0


def handle_abort(reason, *, pages_done=None):
    print(f"\nSTOPPED: {reason}")
    saved = saved_page_count()
    if saved:
        print(f"Screenshots kept on disk: {saved} file(s) in {OUTPUT_DIR}/")
    elif pages_done is not None:
        print(f"Pages counted before stop: {pages_done}")


def screenshot_bytes():
    img = pyautogui.screenshot(region=REGION)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def update_total_pages(count):
    script_path = os.path.abspath(__file__)
    with open(script_path, encoding="utf-8") as f:
        content = f.read()
    new_content = re.sub(
        r"^TOTAL_PAGES = \d+.*$",
        f"TOTAL_PAGES = {count}           # Auto-detected page count",
        content,
        count=1,
        flags=re.MULTILINE,
    )
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(new_content)


def countdown(message):
    print(message)
    for i in range(STARTUP_DELAY, 0, -1):
        print(f"Starting in {i}...")
        time.sleep(1)


def count_pages():
    """Flip through the book from page 1 until the page stops changing."""
    print("=== PAGE COUNT MODE ===")
    print("1. Open your ebook at PAGE 1 in fullscreen (F11).")
    print("2. Click inside the book so the browser has focus.")
    print("3. Keep mouse away from screen corners. Use Ctrl+C here to stop.\n")
    countdown(f"You have {STARTUP_DELAY} seconds to get ready...")

    print("\nCounting pages... (Ctrl+C to stop)\n")
    focus_reader()

    prev_bytes = None
    total = 0
    completed = False

    try:
        while True:
            total += 1
            current_bytes = screenshot_bytes()

            if prev_bytes and current_bytes == prev_bytes:
                total -= 1
                completed = True
                print(f"\nReached last page. Total pages: {total}")
                break

            print(f"  Page {total}...", end="\r")
            prev_bytes = current_bytes
            turn_page()
            time.sleep(DELAY_BETWEEN_PAGES)

    except KeyboardInterrupt:
        print(f"\nStopped early. Pages counted so far: {total}")
    except pyautogui.FailSafeException:
        handle_abort("Fail-safe triggered (mouse moved to a screen corner).", pages_done=total)

    if completed and total > 0:
        update_total_pages(total)
        print(f"Updated capture.py → TOTAL_PAGES = {total}")
    elif total > 0 and not completed:
        print(f"Did not update TOTAL_PAGES (stopped early at ~{total} pages).")
    return total


def calibrate():
    """Record the center of the book page so keypresses reach the reader."""
    print("=== CALIBRATION MODE ===")
    print("1. Open your ebook in the browser and press F11 (fullscreen).")
    print("2. Move your mouse to the CENTER of the book page.")
    print("3. Press Enter here to record that position.")
    print("   (Ctrl+C to cancel)\n")
    input("Press Enter when your mouse is on the center of the book page...")
    cx, cy = pyautogui.position()
    print(f"\nRecorded READER_FOCUS_CLICK = ({cx}, {cy})")
    print("Paste that into capture.py, then run:  python capture.py\n")


def focus_reader():
    if READER_FOCUS_CLICK:
        pyautogui.click(*READER_FOCUS_CLICK)
    else:
        w, h = pyautogui.size()
        pyautogui.click(w // 2, h // 2)
    time.sleep(0.3)


def turn_page():
    if PAGE_TURN_METHOD == "click":
        if NEXT_PAGE_CLICK is None:
            print("\nERROR: NEXT_PAGE_CLICK is not set.")
            print("Switch to PAGE_TURN_METHOD = 'key' or set NEXT_PAGE_CLICK.")
            sys.exit(1)
        focus_reader()
        pyautogui.click(*NEXT_PAGE_CLICK)
    else:
        if FOCUS_BEFORE_TURN:
            focus_reader()
        pyautogui.press(PAGE_TURN_KEY)


def screenshots_match(path_a, path_b):
    """Return True if two saved PNGs are identical (same page captured twice)."""
    if not os.path.exists(path_a) or not os.path.exists(path_b):
        return False
    with open(path_a, "rb") as fa, open(path_b, "rb") as fb:
        return fa.read() == fb.read()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--calibrate":
        calibrate()
        sys.exit(0)

    if len(sys.argv) > 1 and sys.argv[1] == "--count-pages":
        count_pages()
        sys.exit(0)

    print("==========================================")
    print(" EBOOK CAPTURE TOOL INITIALIZED ")
    print("==========================================")
    print(f"Page turn: {PAGE_TURN_KEY} arrow key (method={PAGE_TURN_METHOD})")
    print(f"You have {STARTUP_DELAY} seconds to open your ebook in FULLSCREEN (F11)!")
    print("Click inside the book once so the browser has focus.")
    print("------------------------------------------")

    for i in range(STARTUP_DELAY, 0, -1):
        print(f"Starting in {i}...")
        time.sleep(1)

    print("\nCapture started! DO NOT touch your mouse or keyboard.")
    print("To stop: press Ctrl+C in this terminal.")
    print("Emergency stop: move mouse to any screen corner (keeps saved screenshots).\n")

    focus_reader()

    start_page = get_last_saved_page() + 1
    if start_page > 1:
        print(f"Resuming from page {start_page} (found {start_page - 1} already saved).\n")
        print(f"IMPORTANT: Make sure your ebook is open at page {start_page} before continuing!")
        print("------------------------------------------\n")

    pages_saved = start_page - 1
    prev_filename = os.path.join(OUTPUT_DIR, f"page_{start_page - 1:03d}.png") if start_page > 1 else None

    try:
        for page_num in range(start_page, TOTAL_PAGES + 1):
            filename = os.path.join(OUTPUT_DIR, f"page_{page_num:03d}.png")

            screenshot = pyautogui.screenshot(region=REGION)
            screenshot.save(filename)

            print(f"[{page_num}/{TOTAL_PAGES}] Saved: {filename}")
            pages_saved = page_num

            if STOP_ON_DUPLICATE and prev_filename and screenshots_match(prev_filename, filename):
                print("\nSTOPPED: Page did not change — same image as previous capture.")
                print("The page-turn click/key is not working for this reader.")
                if PAGE_TURN_METHOD == "click":
                    print("Fix: run  python capture.py --calibrate  and set NEXT_PAGE_CLICK.")
                else:
                    print(f"Fix: try PAGE_TURN_METHOD = 'click' or change PAGE_TURN_KEY.")
                os.remove(filename)
                break

            prev_filename = filename

            if page_num < TOTAL_PAGES:
                turn_page()
                time.sleep(DELAY_BETWEEN_PAGES)

        else:
            print("\nSUCCESS: All pages captured!")

    except KeyboardInterrupt:
        handle_abort("Process interrupted (Ctrl+C).", pages_done=pages_saved)
    except pyautogui.FailSafeException:
        handle_abort("Fail-safe triggered (mouse moved to a screen corner).", pages_done=pages_saved)
