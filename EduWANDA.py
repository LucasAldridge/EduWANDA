# BS
import sounddevice as sd
import numpy as np
# other BS
import serial
import json
import time
import threading
# LLM instructions and tools
from instructions import instructionsedu, instructionsLA, instructionsmath, instructionssci, instructionssocial
from tools import *
# Ai API imports
from elevenlabs.client import ElevenLabs
from elevenlabs import ElevenLabs
from openai import OpenAI
from openai import AsyncOpenAI
# Player requirements
import subprocess
import mpv
# Speech recognition
import speech_recognition
import speech_recognition as sr
# Speech recognition and MPV settings
recognizer = speech_recognition.Recognizer()
recognizer.pause_threshold = 1
player = mpv.MPV()
# API keys
ELclient = ElevenLabs(api_key="",)
openai = AsyncOpenAI(api_key="")
OAIclient = OpenAI(api_key="")
coldwords = ['thank you wanda', 'you are dismissed' , 'goodbye wanda' ]
promptcontext = []
counter = 0
mode = instructionsedu
color = [0,100,100]
modelist = [instructionsmath , instructionssocial , instructionssci , instructionsLA]
modecolors = {
    0: [255,0,0],
    1: [0,0,255],
    2: [0,255,0],
    3: [100,0,100]
}
def callback(recognizer, audio):
    global counter
    global promptcontext
    try:
        transcription = recognizer.recognize_google(audio).lower() 
        print(transcription)
    except speech_recognition.exceptions.UnknownValueError:
        transcription = ''
        print("couldn't decipher that but keep going!")
    if 'shut up' in transcription:
        counter = 0 
        if mpv_process.poll() == None:
            mpv_process.terminate()
            promptcontext.append("your response: " + fullresponse)
    if 'thank you wanda' in transcription:
        print('coldword detected')
        counter = 0 
        promptcontext = []
        try:
            mpv_process.stdin.close()
        except:
            print("wasn't open, but that's okay")
    if counter == 1 and not transcription == '' and not 'shut up' in transcription:
        print('counter = 1 and response to be generated')
        try:
            james = mpv_process.poll()
        except:
            print('retard')
        try:
            if james == None:
                mpv_process.terminate()
                promptcontext.append("your response: " + fullresponse)
                print('FULL RESPONSE' + fullresponse)
        except:
            print("doesn't exist yet")
        if len(promptcontext) > 5:
            promptcontext.pop(0)
        threading.Thread(
                target=apicall,
                args=(" ".join(promptcontext), transcription),
                daemon=True
            ).start()
    if 'hey wanda' in transcription:
        print('hotword found!')
        counter = 1
#        promptcontext.append('user: ' + transcription + ' agent: ' + fullresponse)
def apicall(context, prompt):
    global fullresponse
    chunkvault = []
    fullresponse = []
    mpv_command = [
    "mpv",        # or full path like r"C:\mpv\mpv.exe"
    "--no-cache",
    "--no-terminal",
    "--", "-"         # read audio data from stdin
    ]
    global mpv_process
    mpv_process = subprocess.Popen(
        mpv_command,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    response = OAIclient.responses.create(         
        model="gpt-4.1-mini",
        instructions= instructionsedu,
        tools = tools,
        input= context + prompt,
        stream=True
    )   
    promptcontext.append("user prompt: " + prompt)
    for chunk in response:
        if chunk.type =="response.function_call_arguments.done":
            print(chunk)
            if "math" in chunk.arguments or "socialstudies" in chunk.arguments or "science" in chunk.arguments or "languagearts" in chunk.arguments:
                print(chunk.arguments)
                index = int(change_mode(chunk.arguments))
                print('index is' + str(index))
                color = modecolors[change_mode(chunk.arguments)]
                mode = modelist[change_mode(chunk.arguments)]
                #lights(modecolors[change_mode(chunk.arguments)], 0, 'on')
                print(mode)
        if chunk.type =="response.output_text.delta":
            chunkvault.append(chunk.delta)
            fullresponse.append(chunk.delta)
            if chunk.delta == '.' or chunk.delta == '!' or chunk.delta == '?' or chunk.delta == '.\n':
                print(chunkvault)
                
                audio = ELclient.text_to_speech.stream(
                    voice_id="DYkrAHD8iwork3YSUBbs",
                    text= ''.join(chunkvault) ,
                    model_id="eleven_turbo_v2", 
                )
                otheraudio = b""
                chunkvault = []
                #lights([255,0,0], '2', 'on')
                for section in audio:
                    if section is not None:
                        mpv_process.stdin.write(section)
                        mpv_process.stdin.flush()
                        endtime = time.time()
                        otheraudio += section
    if mpv_process.stdin:
        print('closing stdin')
        mpv_process.stdin.close()
        promptcontext.append("your response: " + str(fullresponse))
    #lights(color,0,'on')

    fullresponse =''.join(fullresponse)
def lights(color, fx, on, ):
    ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
    color= {"seg":[{"col":[color]}]}
    state = {"on":True}
    effects = {"seg":[{"fx":fx}]}
    brightness = {"bri":10}
    components = [color, state, effects, brightness]
    for i in range(len(components)):
        payload = json.dumps(components[i]) + "\n"
        ser.write(payload.encode("utf-8"))
    ser.close()

recognizer = sr.Recognizer()
mic = sr.Microphone()
with mic as source:
    recognizer.adjust_for_ambient_noise(source, duration = 1)
stop_listening = recognizer.listen_in_background(mic, callback)

while(True):
    time.sleep(10)
