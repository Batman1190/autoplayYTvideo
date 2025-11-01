"""
automated_play_close_open.py

Opens a URL, attempts to start playback, waits PLAY_SECONDS,
then closes the current tab and opens a new one to load the URL again.
Repeats PLAYS times.

Requires:
  pip install selenium webdriver-manager
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import JavascriptException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

# ---------- CONFIG ----------
URL = "https://www.youtube.com/watch?v=_CMThnVhO5Q"
PLAYS = 10
PLAY_SECONDS = 60
HEADLESS = False   # True to run without a visible browser window (may affect autoplay)
# ----------------------------

def make_driver():
    chrome_opts = Options()
    if HEADLESS:
        chrome_opts.add_argument("--headless=new")
    chrome_opts.add_argument("--disable-infobars")
    chrome_opts.add_argument("--disable-extensions")
    chrome_opts.add_argument("--no-sandbox")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_opts)
    driver.set_page_load_timeout(30)
    return driver

def try_play_html5_video(driver):
    play_script = """
    const v = document.querySelector('video');
    if (!v) { return "no-video"; }
    try {
      v.muted = true;
      const p = v.play();
      if (p && typeof p.then === 'function') {
        return p.then(() => "played").catch(() => "play-failed");
      }
      return "played";
    } catch (e) {
      return "exception";
    }
    """
    try:
        # synchronous fallback (execute_script) is used if execute_async_script fails
        return driver.execute_script(play_script)
    except JavascriptException:
        try:
            return driver.execute_script(play_script)
        except Exception:
            return "js-error"
    except WebDriverException:
        return "js-error"

def try_click_play_buttons(driver):
    selectors = [
        "button[aria-label*='play']",
        "button[title*='play']",
        "button[class*='play']",
        "div[class*='play']",
        "a[class*='play']",
        "[role='button'][aria-label*='play']",
        "button"
    ]
    candidates = []
    try:
        for sel in selectors:
            elems = driver.find_elements(By.CSS_SELECTOR, sel)
            for e in elems:
                try:
                    if e.is_displayed():
                        candidates.append(e)
                except Exception:
                    continue

        if not candidates:
            all_buttons = driver.find_elements(By.TAG_NAME, "button")
            for b in all_buttons:
                try:
                    txt = (b.get_attribute("aria-label") or "") + (b.text or "")
                    if "play" in txt.lower():
                        candidates.append(b)
                except Exception:
                    continue

        for c in candidates:
            try:
                c.click()
                time.sleep(0.5)
                return True
            except Exception:
                continue
    except Exception:
        return False
    return False

def try_send_space(driver):
    try:
        body = driver.find_element(By.TAG_NAME, "body")
        body.send_keys(Keys.SPACE)
        time.sleep(0.5)
        return True
    except Exception:
        return False

def attempt_playback_cycle(driver):
    res = try_play_html5_video(driver)
    if isinstance(res, str) and ("played" in res or "playing" in res):
        return True

    if try_click_play_buttons(driver):
        return True

    if try_send_space(driver):
        return True

    try:
        click_center_js = """
        const el = document.elementFromPoint(window.innerWidth/2, window.innerHeight/2);
        if(el){ el.click(); return "clicked"; } else { return "no-target"; }
        """
        out = driver.execute_script(click_center_js)
        if out == "clicked":
            return True
    except Exception:
        pass

    return False

def open_new_tab_and_close_current(driver):
    """
    Safely open a new tab (about:blank), then close the current tab,
    then switch to the new tab and return.
    """
    current = driver.current_window_handle
    # open a new blank tab
    driver.execute_script("window.open('about:blank');")
    # find the new handle (the one not equal to current)
    handles = driver.window_handles
    new_handle = None
    for h in handles:
        if h != current:
            new_handle = h
            break
    # close current tab
    driver.close()
    # switch to new tab
    if new_handle:
        driver.switch_to.window(new_handle)
    else:
        # fallback: switch to whatever remains
        if driver.window_handles:
            driver.switch_to.window(driver.window_handles[0])

def main():
    driver = make_driver()
    try:
        # ensure at least one blank tab so we don't start with 0 windows
        driver.get("about:blank")
        for i in range(PLAYS):
            print(f"[{i+1}/{PLAYS}] Loading {URL} ...")
            try:
                driver.get(URL)
            except Exception as e:
                print("Page load error:", e)
                time.sleep(2)
                try:
                    driver.refresh()
                except Exception:
                    pass

            time.sleep(2)  # let page settle

            started = attempt_playback_cycle(driver)
            if started:
                print("Playback attempt started. Waiting", PLAY_SECONDS, "seconds...")
            else:
                print("Could not explicitly start playback. Waiting", PLAY_SECONDS, "seconds anyway...")

            time.sleep(PLAY_SECONDS)

            # If not last iteration, close current tab and open a fresh one to load next cycle
            if i < PLAYS - 1:
                print("Closing current tab and opening a new tab for next round...")
                try:
                    open_new_tab_and_close_current(driver)
                except Exception as e:
                    print("Tab-switching fallback error:", e)
                    # as fallback navigate to about:blank then continue
                    try:
                        driver.get("about:blank")
                    except Exception:
                        pass
                time.sleep(1)
            else:
                print("Final round complete. Will close browser.")

    finally:
        try:
            driver.quit()
        except Exception:
            pass

if __name__ == "__main__":
    main()
