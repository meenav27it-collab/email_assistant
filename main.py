from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class RequestBody(BaseModel):
    text: str

@app.get("/")
def home():
    return {"status": "running", "message": "MailGen API working 🚀"}

@app.post("/generate")
def generate(req: RequestBody):
    return {
        "subject": f"Offer on {req.text}",
        "body": f"Hi, check our new {req.text} offer!",
        "cta": "Click Now"
    }