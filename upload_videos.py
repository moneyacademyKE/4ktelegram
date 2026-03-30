import os
import asyncio
import re
import math
import random
from telethon import TelegramClient, events, types, utils
from telethon.tl.functions.channels import CreateChannelRequest, UpdateUsernameRequest
from telethon.tl.functions.upload import SaveBigFilePartRequest, SaveFilePartRequest
from telethon.tl.types import InputPeerChannel
from dotenv import load_dotenv
from tqdm import tqdm
import sqlite3

# Load configuration
load_dotenv()

API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
PHONE_NUMBER = os.getenv('PHONE_NUMBER')
ROOT_FOLDER = os.getenv('ROOT_FOLDER', 'C:/Users/Lenovo/Videos/4K Tokkit')

# Supported video formats
VIDEO_EXTENSIONS = ('.mp4', '.mkv', '.mov', '.avi', '.wmv', '.flv', '.webm')

def get_part_size(file_size):
    if file_size <= 10 * 1024 * 1024:
        return 128 * 1024
    if file_size <= 100 * 1024 * 1024:
        return 256 * 1024
    return 512 * 1024

async def fast_upload(client, file_path, progress_callback=None):
    """Custom high-speed parallel uploader that is disk-friendly (sequential reads)"""
    file_size = os.path.getsize(file_path)
    part_size = get_part_size(file_size)
    part_count = math.ceil(file_size / part_size)
    is_big = file_size > 10 * 1024 * 1024  # > 10MB
    
    file_id = random.getrandbits(63)
    uploaded_size = 0
    
    # Progress tracking queue
    queue = asyncio.Queue(maxsize=16) 
    
    async def worker():
        nonlocal uploaded_size
        while True:
            item = await queue.get()
            if item is None:
                queue.task_done()
                break
            
            part_index, data = item
            try:
                if is_big:
                    await client(SaveBigFilePartRequest(file_id, part_index, part_count, data))
                else:
                    await client(SaveFilePartRequest(file_id, part_index, data))
                
                uploaded_size += len(data)
                if progress_callback:
                    # If it's a coroutine, ensure it runs
                    if asyncio.iscoroutinefunction(progress_callback):
                        asyncio.ensure_future(progress_callback(uploaded_size, file_size))
                    else:
                        progress_callback(uploaded_size, file_size)
            finally:
                queue.task_done()

    # Launch workers (parallel network connections)
    worker_count = 10
    workers = [asyncio.create_task(worker()) for _ in range(worker_count)]
    
    # Sequential disk read
    try:
        with open(file_path, 'rb') as f:
            for i in range(part_count):
                data = f.read(part_size)
                if not data:
                    break
                await queue.put((i, data))
    except Exception as e:
        # Cancel workers if reading fails
        for w in workers:
            w.cancel()
        raise e
            
    # Shutdown workers
    for _ in range(worker_count):
        await queue.put(None)
        
    await asyncio.gather(*workers)
    
    # Return the resulting InputFile
    if is_big:
        return types.InputFileBig(file_id, part_count, os.path.basename(file_path))
    else:
        # For non-big files, standard Telethon upload is safer and fast enough.
        return await client.upload_file(file_path)

async def upload_progress(current, total, bar):
    bar.update(current - bar.n)

def sanitize_username(title):
    clean = re.sub(r'[^a-zA-Z0-9]', '_', title).lower()
    clean = re.sub(r'_+', '_', clean).strip('_')
    suffix = "_4kt"
    if len(clean) < 5:
        clean = f"user_{clean}"
    return f"{clean[:28]}{suffix}"

def get_video_description(folder_name, video_name):
    """Fetch video description from 4K Tokkit SQLite database"""
    db_path = os.path.join(ROOT_FOLDER, 'data.sqlite')
    if not os.path.exists(db_path):
        return None
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 4K Tokkit uses relative paths like '/folder_name/video_name'
        # We search for the exact relative path match
        relative_path = f"/{folder_name}/{video_name}"
        
        cursor.execute(
            "SELECT description FROM MediaItems WHERE relativePath = ? LIMIT 1", 
            (relative_path,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row and row[0]:
            return row[0].strip()
    except Exception as e:
        print(f"Error fetching description for {video_name}: {e}")
    
    return None

async def create_public_channel(client, title):
    print(f"Creating Public Channel: {title}")
    try:
        result = await client(CreateChannelRequest(
            title=title,
            about=f"Uploaded videos for {title}",
            megagroup=False
        ))
        new_channel = result.chats[0]
        username = sanitize_username(title)
        
        try:
            await client(UpdateUsernameRequest(channel=new_channel, username=username))
            print(f"Public channel created: t.me/{username}")
        except Exception as e:
            print(f"Warning: Could not set public username '@{username}'. Details: {e}")
            print("Channel will remain Private.")
            
        return new_channel
    except Exception as e:
        print(f"Error creating channel '{title}': {e}")
        return None

async def main():
    global API_ID, API_HASH, PHONE_NUMBER, ROOT_FOLDER
    
    if not API_ID or not API_HASH:
        print("Missing API_ID or API_HASH in .env file.")
        return

    client = TelegramClient('uploader_session', API_ID, API_HASH)
    await client.start(phone=PHONE_NUMBER)
    print(f"Logged in as { (await client.get_me()).first_name }")

    # PREVENT DUPLICATION
    print("Checking for existing channels...")
    dialogs = await client.get_dialogs()
    existing_channels = {d.name: d.entity for d in dialogs if (d.is_channel or d.is_group)}

    if not os.path.exists(ROOT_FOLDER):
        print(f"Error: Root folder '{ROOT_FOLDER}' does not exist.")
        return

    subfolders = [f for f in os.listdir(ROOT_FOLDER) if os.path.isdir(os.path.join(ROOT_FOLDER, f))]
    
    if not subfolders:
        print(f"No folders found in '{ROOT_FOLDER}'.")
        return

    print(f"Processing {len(subfolders)} folders...")

    for folder_name in subfolders:
        folder_path = os.path.join(ROOT_FOLDER, folder_name)
        videos = [f for f in os.listdir(folder_path) if f.lower().endswith(VIDEO_EXTENSIONS)]
        
        if not videos:
            continue

        print(f"\n[Folder] Processing: {folder_name} ({len(videos)} videos)")
        
        # USE EXISTING OR CREATE NEW
        if folder_name in existing_channels:
            print(f"Using existing channel: {folder_name}")
            channel = existing_channels[folder_name]
        else:
            channel = await create_public_channel(client, folder_name)
            
        if not channel:
            continue

        await asyncio.sleep(2)

        for video_name in videos:
            file_path = os.path.join(folder_path, video_name)
            file_size = os.path.getsize(file_path)
            
            print(f"[*] Uploading: {video_name} ({file_size / (1024*1024):.2f} MB)")
            
            with tqdm(total=file_size, unit='B', unit_scale=True, desc=video_name) as bar:
                try:
                    # 1. Use high-speed parallel uploader logic
                    input_file = await fast_upload(
                        client, 
                        file_path, 
                        progress_callback=lambda c, t: asyncio.ensure_future(upload_progress(c, t, bar))
                    )
                    
                    # 2. Finally send the file to the channel
                    description = get_video_description(folder_name, video_name)
                    caption = description if description else video_name

                    await client.send_file(
                        channel,
                        input_file,
                        caption=caption,
                        force_document=False,
                        supports_streaming=True
                    )
                    
                    # 3. SUCCESS - DELETE LOCAL FILE
                    try:
                        os.remove(file_path)
                        # print(f"🗑 Deleted local file: {video_name}")
                    except Exception as e:
                        print(f"⚠️ Could not delete local file {video_name}: {e}")

                except Exception as e:
                    print(f"[!] Failed to process {video_name}: {e}")

        print(f"[Done] Finished folder: {folder_name}. Waiting 5 seconds...")
        await asyncio.sleep(5)

    print("\n[Finished] All tasks completed.")
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
