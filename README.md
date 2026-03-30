# 🚀 4K Telegram Uploader

A robust, high-performance tool for automatically uploading videos from **4K Tokkit** to **Telegram**. It creates dedicated public channels for each subfolder, fetches video descriptions from the local SQLite database, and handles large files with a custom parallel uploader.

## ✨ Features

-   **⚡ High-Speed Parallel Uploads**: Uses a custom-built parallel uploader (optimized for Telethon) with 10 concurrent workers.
-   **💾 SQLite Metadata Integration**: Automatically retrieves original TikTok descriptions from `data.sqlite`.
-   **📁 Smart Organization**: Maps local folders to Telegram channels (uses existing channels or creates new ones).
-   **🎥 Large File Support**: Optimized handling for files over 2GB using the `InputFileBig` protocol.
-   **🧹 Auto-Cleanup**: Automatically deletes local files after successful upload to save disk space.
-   **🔥 Progress Tracking**: Real-time progress bars for each upload.

## 🛠 Prerequisites

-   Python 3.8+
-   A Telegram account with an [API ID and API Hash](https://my.telegram.org)
-   [4K Tokkit](https://www.4kdownload.com/products/tokkit/) installed (or a folder structured as `ROOT/User/Videos`).

## ⚙️ Setup

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/criticalinsight/4ktelegram.git
    cd 4ktelegram
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure environment variables**:
    Rename `.env.example` to `.env` and fill in your credentials:
    ```ini
    API_ID=your_api_id
    API_HASH=your_api_hash
    PHONE_NUMBER=+1234567890
    ROOT_FOLDER=C:/Users/Lenovo/Videos/4K Tokkit
    ```

## 🚀 Usage

Run the script:
```bash
python upload_videos.py
```

The script will:
1.  Log into your Telegram account.
2.  Scan the `ROOT_FOLDER` for subdirectories containing videos.
3.  For each folder, check for an existing Telegram channel with the same name.
4.  If not found, create a new public channel.
5.  Upload each video with its description from the database as a caption.
6.  Delete the local video upon successful upload.

## 🛡 Security Note

-   **Session files**: The script creates `uploader_session.session`. This contains sensitive login credentials; **never share it**.
-   **Git Ignore**: The `.gitignore` is configured to prevent your `.env` and session files from being uploaded to GitHub.
