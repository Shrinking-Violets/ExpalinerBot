import os
import re

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()


app = FastAPI(title="Exlainer Bot API")
app.mount("/static", StaticFiles(directory="static"), name="static")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class ProblemSubmissions(BaseModel):
    problem_description: str
    python_solutions: str

SYSTEM_PROMPT = """
You are a strict Data Structures and Algorithms (DSA) tutor. 
The user will provide a LeetCode problem description and their Python solution.
Your ONLY job is to explain the Big-O time complexity and space complexity of their provided solution in plain, easy-to-understand English.
Return your answer in exactly this format:

Time Complexity: O(...)

Space Complexity: O(...)

Explanation:
Explain in simple English why the solution has these complexities.

Do not provide another solution.
Do not rewrite the code.
Only analyze the complexity of the code they wrote.
"""
def extract_complexity(text):
    time_match = re.search(
        r"Time Complexity:\s*O\((.*?)\)", text, re.IGNORECASE
    )
    
    space_match = re.search(
        r"Space Complexity:\s*O\((.*?)\)", text, re.IGNORECASE
    )
    return {
        "time": time_match.group(1) if time_match else None,
        "space": space_match.group(1) if space_match else None
    }

@app.get("/", response_class=HTMLResponse)
def home():
    with open("static/index.html","r", encoding="utf-8") as file:
        return file.read()

@app.post("/explain")
def explain_problem(submission: ProblemSubmissions):
    try:
        user_message = f"Problem:/n{submission.problem_description}\n\nMy Solution:\n{submission.python_solutions}"
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.2,
            max_tokens=500
        )
        big_o_explanation = response.choices[0].message.content.strip()
        complexity = extract_complexity(big_o_explanation)
        
        return{
            "status": "success",
            "time_complexity": complexity["time"],
            "space_complexity": complexity["space"],
            "explanation": big_o_explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))