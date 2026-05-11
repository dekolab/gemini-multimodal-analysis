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
    video = client.files.upload(file=file_path)


    while video.state.name == "PROCESSING":
        print("Waiting for video to process...")
        await asyncio.sleep(5)
        video = client.files.get(name=video.name)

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
def analyse_video(video, prompt_file):
    with open(prompt_file, "r", encoding="utf-8") as file:
        loaded_prompt = file.read()

    response = client.models.generate_content(
        model="gemini-3-flash-preview", contents=[video, loaded_prompt]
    )

    print(response.text)
    with open(output_file, "w") as f:
        f.write(response.text)