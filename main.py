import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


app = FastAPI(title="Exlainer Bot API")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class ProblemSubmissions(BaseModel):
    problem_description: str
    python_solutions: str

SYSTEM_PROMPT = """
You are a strict Data Structures and Algorithms (DSA) tutor. 
The user will provide a LeetCode problem description and their Python solution.
Your ONLY job is to explain the Big-O time complexity and space complexity of their provided solution in plain, easy-to-understand English.
DO NOT provide alternative code solutions. DO NOT solve the problem for them. 
Only analyze the complexity of the code they wrote.
"""

@app.get("/")
def read_root():
    return{"status": "API is running!"}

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

        return{
            "status": "success",
            "big_o_explanation": big_o_explanation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))