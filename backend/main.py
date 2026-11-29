from fastapi import FastAPI 

app = FastAPI(
    title="AI Chatbot API",
    description="Backend API for our AI Chatbot",
    version="1.0.0"
)


@app.get("/")
def home():
    return{
        "message":"Welcome to AI Chatbot API",
        "status":"success"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Server is running"
    }
