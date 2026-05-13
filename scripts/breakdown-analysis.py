from dotenv import load_dotenv
from pathlib import Path
import time
import asyncio
from ffmpeg import AsyncFFmpeg
import openai

async def extract_frames(video_path, output_folder, fps=1):
    (
        ffmpeg
        .input(video_path)
        .filter('fps', fps=fps)
        .output(f'{output_folder}/{video_path.stem}/frame_%04d.jpg')
        .run()
    )

async def extract_audio(video_path, output_folder):
    (
        ffmpeg
        .input(video_path)
        .output(f'{output_folder}/{video_path.stem}/audio.wav')
        .run()
    )

async def transcribe_audio(audio_path):
    transcript = openai.Audio.transcribe("whisper-1", audio_path)
    return transcript['text']

async def analyse_frame(frame_path, prompt):
    with open(frame_path, "rb") as image_file:
        image_data = image_file.read()

    response = openai.Image.create(
        model="gemini-3-flash-preview",
        contents=[image_data, prompt]
    )
    return response.text

async def analyse_transcript(transcript, prompt):
    response = openai.Text.create(
        model="gemini-3-flash-preview",
        contents=[transcript, prompt]
    )
    return response.text

async def analyse_pipeline(video_path, prompt_file, output_file):

    # Step 1: Extract frames and audio
    await extract_frames(video_path, "output/frames")
    await extract_audio(video_path, "output/audio")

    #Step 2: Transcribe audio
    transcript = await transcribe_audio()

    # Step 3: Load prompt
    with open(prompt_file, "r", encoding="utf-8") as file:
        loaded_prompt = file.read()

    # Step 4: Analyse frames and transcript
    frame_analysis = await analyse_frame()
    transcript_analysis = await analyse_transcript()

    # Step 5: Save results
    

