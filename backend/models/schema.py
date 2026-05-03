from pydantic import BaseModel

class InputData(BaseModel):
    cpu: int
    memory: int
    requests: int