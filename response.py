import json

class Resopse_helper:
    def __init__(self):
        self.respose_v1 = {
    "model": str,
    "type": str,
    "reasoning_effort": str,
    "created_at": int,
    "input": str,
    "output": str, 
    "contextID": int,
    "messageID": int,
    "userID": int,
    "inference_time_ms": int,
    "usage": {
    "input_tokens": int,
    "output_tokens": int,
    "total_tokens": int
    },
    "status": str,
    "used_tool": bool
    }
        self.response_cache = []
    def add_resonpse_v1(self, type) -> int:
        num = len(self.response_cache)
        self.response_cache.append({
            "model": "defoko",
            "type": "default",
            "reasoning_effort": "low",
            "created_at": 0,
            "input": "",
            "output": "", 
            "contextID": 0,
            "messageID": 0,
            "userID": 0,
            "inference_time_ms": 0,
            "usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0
            },
            "status": "default",
            "used_tool": False
        })
        return num
    def add_arg(self, info: tuple) -> bool:
        num = info[0]
        key = info[1]
        vel = info[2]
        data = self.response_cache[num]

        keys = list(data.keys())

        if key not in keys or not(type(vel) == self.respose_v1[key]):
            return False
        else:
            data[key] = vel
            return True