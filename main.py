from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Exlainer Bot API")

class ProblemSubmissions(BaseModel):
    problem_description: str
    python_solutions: str

@app.get("/")
def read_root():
    return{"status": "API is running!"}

@app.post("/explain")
def explain_problem(submission: ProblemSubmissions):



    return{
        "message": "Endpoint hit successfully. LLM integration pending.",
        "received_problem": submission.problem_description[:50] + "...",
        "received_solution": submission.python_solution,
        "placeholder_big_o": "O(?) - Explanation coming soon!"
    }