# AutoPlayURL

Automated browser script that opens a URL, attempts to start playback, waits for a specified duration, then refreshes and repeats the process multiple times.

## Description

This Python script uses Selenium WebDriver to automate browser interactions for automated playback of media URLs. It opens a URL (default: YouTube video), attempts to start playback using multiple strategies, waits for a configurable duration, then closes the current tab and opens a new one to repeat the cycle.

## Requirements

- Python 3.x
- Chrome browser installed
- Required Python packages (see Installation)

## Installation

1. Clone or download this repository

2. Install required dependencies:
   ```bash
   pip install selenium webdriver-manager
   ```

## Configuration

Edit the configuration variables at the top of `automated_play_refresh.py`:

```python
URL = "https://www.youtube.com/watch?v=_CMThnVhO5Q"  # URL to open and play
PLAYS = 10                                            # Number of playback cycles
PLAY_SECONDS = 60                                     # Duration to wait per cycle (in seconds)
HEADLESS = False                                      # Run browser in headless mode (True/False)
```

## Usage

Run the script:

```bash
python automated_play_refresh.py
```

The script will:
1. Open Chrome browser (ChromeDriver is automatically managed)
2. Load the configured URL
3. Attempt to start playback using multiple methods:
   - Direct HTML5 video element play
   - Clicking play buttons
   - Sending spacebar key
   - Clicking center of page
4. Wait for the specified duration
5. Close the current tab and open a new one
6. Repeat for the configured number of cycles

## Features

- **Automatic ChromeDriver Management**: Uses `webdriver-manager` to automatically download and manage ChromeDriver
- **Multiple Playback Strategies**: Attempts various methods to start playback (video element, buttons, keyboard)
- **Configurable**: Easy-to-modify settings for URL, number of plays, duration, and headless mode
- **Error Handling**: Robust error handling for page loads, tab switching, and playback attempts
- **Progress Tracking**: Console output shows current cycle progress

## How It Works

1. Creates a Chrome WebDriver instance with configured options
2. For each playback cycle:
   - Loads the target URL
   - Attempts to start playback using multiple fallback strategies
   - Waits for the configured duration
   - Opens a new tab and closes the current one (except on the last cycle)
3. Closes the browser when all cycles are complete

## Notes

- Running in headless mode (`HEADLESS = True`) may affect autoplay behavior, as some sites detect headless browsers
- The script mutes videos when attempting HTML5 video playback
- Page load timeout is set to 30 seconds
- Make sure Chrome browser is installed on your system

## License

This project is provided as-is for educational and testing purposes.

