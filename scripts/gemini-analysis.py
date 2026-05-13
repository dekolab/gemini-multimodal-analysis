from google import genai
from dotenv import load_dotenv
from pathlib import Path
import time
import asyncio

load_dotenv()
client = genai.Client()

lock = asyncio.Lock()
sem = asyncio.Semaphore(10)

'''
    Load a video file and wait for it to be processed by the Gemini model.
'''
async def load_video(file_path):
    video = await client.aio.files.upload(file=file_path)

    while video.state.name == "PROCESSING":
        print("Waiting for video to process...")
        await asyncio.sleep(2)
        video = await client.aio.files.get(name=video.name)

    return video

'''
    Analyse the video using the Gemini model (gemini-3-flash) and a custom prompt.
    
    Input: 
        video: The video file to be analyzed.
        prompt_file: A text file containing the custom prompt for analysis.
        video_path: The path to the video file (used for logging purposes).
        retries: The number of times to retry the analysis in case of failure.
        delay: The initial delay (in seconds) between retries, which will be doubled after each failed attempt.

    Output:
        The analysis results from the Gemini model.
'''
async def analyse_video(video, prompt_file, video_path, retries=3, delay=10):
    with open(prompt_file, "r", encoding="utf-8") as file:
        loaded_prompt = file.read()

    for attempt in range(retries):
        try:
            print(f"Analysing: {video.name} with Gemini model...")
            response = await client.aio.models.generate_content(
                model="gemini-3-flash-preview", contents=[video, loaded_prompt]
            )
            return f"{video.name}, {response.text}\n"

        except Exception as e:
            if attempt < retries - 1:
                print(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
                await asyncio.sleep(delay * (2 ** attempt))
            else:
                raise

'''
    Oops, forgot to prevent data race.
'''
async def write_to_file(content, file_path):
    global shared_counter

    async with lock:
       
        with open(file_path, "a") as f:
            f.write(content)

'''

Complete pipeline to load a video, analyze it with a custom prompt, and save the results to an output file.

Input:
    video_path: The path to the video file to be analyzed.
    prompt_file: The path to the text file containing the custom prompt for analysis.
    output_file: The path to the file where the analysis results will be saved.

Output:
    The analysis results from the Gemini model, saved to the specified output file.

'''
async def complete_pipeline(video_path, prompt_file, output_file):
    
    async with sem:
        video = await load_video(video_path)
        response = await analyse_video(video, prompt_file, video_path)

        await write_to_file(response, output_file)
        await client.aio.files.delete(name=video.name)

###########################################################################################################################################################################
#
# I'm like hyper proud with this because I barely vibecoded this lol. I just go thru the python documentation of asyncio and break my brain trying to understand coroutine.
# Yes, I will announce it in the comment because code should be someone expression or something. Also since I wrote it, It might crash highkey. Eh this is still in beta.
#
##############################################################################################################################################################################

'''

Main function to execute the complete pipeline for a list of videos, using a specified prompt and output file.

'''
async def main():
    
    # Made list from the directory (../media)
    media_dir = Path("/home/erinmq/Projects/video-analysis/gemini-multimodal-analysis/media2")
    video_ls = [f for f in media_dir.iterdir() if f.is_file()]
    prompt_file = "prompts/ai-prompt-2.txt"
    output_file = "output/output.csv"

    results = await asyncio.gather(
        # *[complete_pipeline(str(video_path), prompt_file, f"output/tiktok-test/{video_path.stem}_results.txt") for video_path in video_ls]
        *[complete_pipeline(str(video_path), prompt_file, output_file) for video_path in video_ls]
    )

    print("All videos have been processed.")

if __name__ == "__main__":
    asyncio.run(main())