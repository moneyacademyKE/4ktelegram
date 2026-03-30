# 🏛️ Architecture Documentation

The **4K Telegram Uploader** is designed for efficient, large-scale media migration from local storage to Telegram. This document explains the core technical decisions and components.

## 📁 System Components

1.  **`upload_videos.py`**: The main execution script. It manages the lifecycle of the upload process (scanning, creating channels, invoking the uploader).
2.  **`uploader_session.session`**: A Telethon session storage file. It uses persistent SQLite-based storage for Telegram credentials.
3.  **`data.sqlite`**: The 4K Tokkit database. This is used as a read-only source for fetching TikTok captions and metadata using relative file paths as keys.

## 🚀 Custom High-Speed Uploader (`fast_upload`)

Unlike the standard `client.upload_file()` in Telethon, which is sequential, our `fast_upload` implementation is optimized for **disk and network performance**:

-   **Sequential Disk Reads**: Buffers file data in order to minimize disk head movement (important for HDDs).
-   **Parallel Network Transfers**: Uses an `asyncio.Queue` and a configurable number of workers (default: 10) to upload file parts simultaneously.
-   **Part Size Optimization**: Dynamically adjusts part sizes (128KB - 512KB) based on file size for optimal throughput.
-   **InputFile Protocols**: Automatically switches to `InputFileBig` for files exceeding 10MB to support large-scale video uploads.

## 🗺 Workflow

1.  **Folder-to-Channel Mapping**: The script iterates through top-level directories in the `ROOT_FOLDER`. Each folder name is sanitized (using regex) to create a valid Telegram public username.
2.  **Metadata Lookup**: For every video file, the script performs an indexed search in the `MediaItems` table of the 4K Tokkit database using the combined folder and file names.
3.  **Telegram Channel Provisioning**: If a channel with the folder name doesn't exist, it is created using `CreateChannelRequest`. A public username is assigned if possible; otherwise, it remains private.
4.  **Sequential File Processing**: To prevent system resource exhaustion (Memory/CPU), videos are processed one by one, but their internal chunks are uploaded in parallel.

## 🧹 Resource Management

-   **Memory Safety**: The `asyncio.Queue` has a `maxsize` of 16 to prevent reading the entire file into RAM at once.
-   **Error Handling**: If a network failure occurs, workers are cancelled gracefully, and the local file is **not deleted**, allowing for automatic retries on the next run.
