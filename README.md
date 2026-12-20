# YouTube View Count Search Tool

[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

A Python command-line tool that searches YouTube by keyword and lists only the videos at or above a chosen view count.

## Features

- Searches up to 200 videos matching a keyword, ordered by view count
- Filters videos by one of two thresholds (8 million or 80 million views and above)
- Shows title, URL, view count, publish date, channel, and duration in a Markdown table
- Lets you run as many searches as you like until you quit

## Requirements

- **Python**: Python 3 (tested with 3.12)
- **Dependencies**: `google-api-python-client`, `pandas`, `python-dotenv`, `tabulate`
- **API key**: A YouTube Data API v3 key (available from the [Google Cloud Console](https://console.cloud.google.com/))

## Installation & Usage

### 1. Install the dependencies

```bash
pip install -r requirements.txt
```

### 2. Set the API key

Copy `.env.example` to a file named `.env`, and replace `YOUR_API_KEY` with your own key.

```text
YOUTUBE_API_KEY=YOUR_API_KEY
```

### 3. Run

```bash
python main.py
```

If any required packages are missing, the app shows their names and the command to install them. Run that command, then start the app again.

### 4. Search

1. Enter a search keyword (or `q` to quit).
2. Choose a view count threshold, `A` or `B`.
3. The results table appears, and you return to the keyword prompt.

## Configuration

| Item | Description |
|---|---|
| `YOUTUBE_API_KEY` | YouTube Data API key (in `.env` or an environment variable; the environment variable takes precedence) |
| `MAX_SEARCH_LIMIT` | Maximum number of videos to search (in `main.py`, default `200`) |

The view count thresholds are as follows.

| Choice | On-screen label | Actual threshold |
|---|---|---|
| `A` | 1000万 (10 million) | 8,000,000 views and above |
| `B` | 1億 (100 million) | 80,000,000 views and above |

## Notes / Limitations

- Do not publish or share the `.env` file that contains your key (it is excluded from Git by `.gitignore`).
- Restart the app after changing the key.
- A single search makes up to about 8 API calls. Exceeding your daily quota results in an error.
- The duration of videos 24 hours or longer is shown as "不明" (unknown).
- Results are not saved to a file.
- The on-screen text is available in Japanese only.
