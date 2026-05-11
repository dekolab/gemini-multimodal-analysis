from google import genai
from dotenv import load_dotenv
import time
import asyncio

load_dotenv()
client = genai.Client()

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
        output_file: The file where the analysis results will be saved.

    Output:
        The analysis results from the Gemini model.
'''
async def analyse_video(video, prompt_file):
    print(f" Analysing: {video.name} with Gemini model...")
    with open(prompt_file, "r", encoding="utf-8") as file:
        loaded_prompt = file.read()

    response = await client.aio.models.generate_content(
        model="gemini-3-flash-preview", contents=[video, loaded_prompt]
    )

    return response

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
    video = await load_video(video_path)
    response = await analyse_video(video, prompt_file)

    print(response.text)
    with open(output_file, "w") as f:
        f.write(response.text)

###########################################################################################################################################################################
#
# I'm like hyper proud with this because I barely vibecoded this lol. I just go thru the python documentation of asyncio and break my brain trying to understand coroutine.
# Yes, I will announce it in the comment because code should be someone expression or something. Also because I write it. It might crash tbh.
#
##############################################################################################################################################################################

'''

Main function to execute the complete pipeline for a list of videos, using a specified prompt and output file.

'''
async def main():
    video_ls = []
    prompt_file = "prompts/ai-prompt-1.txt"
    output_file = "output/analysis_results.txt"

    results = await asyncio.gather(
        *[complete_pipeline(f"media/{video_name}", prompt_file, output_file) for video_name in video_ls]
    )

if __name__ == "__main__":
    asyncio.run(main())