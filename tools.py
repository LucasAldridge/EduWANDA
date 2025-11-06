import json
tools = [{
    "type": "function",
    "name": "change_mode",
    "description": "Change AI assistant education mode. When the user needs help with a specific subject and asks, change to that mode and help them.",
    "parameters": {
        "type": "object",
        "properties": {
            "mode": {
                "type": "string",
                "description": "One of WANDA's educational modes ('math' , 'socialstudies' , 'science' , or 'languagearts')"
            }
        },
        "required": [
            "mode"
        ],
        "additionalProperties": False
    }
    
}]
def change_mode(mode):
    modes = ['math' , 'socialstudies' , 'science' , 'languagearts']
    for types in modes:
        if types in mode:
            return modes.index(types)
def change_lights(color,brightness,effect, state):
    ser = serial.Serial('COM8', 115200, timeout=1)
    color= {"seg":[{"col":[color]}]}
    state = {"on":state}
    effect = {"seg":[{"fx":effect}]}
    brightness = {"bri":brightness}
    payload = json.dumps(color , brightness, effect, state) + "\n"
    ser.write(payload.encode("utf-8"))
    ser.close()