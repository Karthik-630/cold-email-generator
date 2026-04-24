import os
import re
import json
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()


class Chain:
    def __init__(self):
        self.llm = ChatGroq(
            temperature=0,
            groq_api_key=os.getenv("GROQ_API_KEY"),
            model_name="llama-3.3-70b-versatile"
        )

    def extract_jobs(self, cleaned_text):
        # FIX: Use PromptTemplate instead of f-string to avoid {} conflicts
        prompt = PromptTemplate.from_template("""
Extract job details from the following text.

Return ONLY valid JSON with no explanation, no markdown, no extra text.

Required format:
{{
    "role": "",
    "experience": "",
    "skills": [],
    "description": ""
}}

TEXT:
{cleaned_text}
""")
        chain = prompt | self.llm
        response = chain.invoke({"cleaned_text": cleaned_text})
        raw_output = response.content.strip()

        # Remove markdown code fences if present
        raw_output = re.sub(r"```(?:json)?", "", raw_output).replace("```", "").strip()

        try:
            # Extract the first JSON object found
            json_match = re.search(r'\{.*\}', raw_output, re.DOTALL)
            if json_match:
                json_string = json_match.group(0)
                parsed_json = json.loads(json_string)
                return parsed_json
            else:
                print("No JSON object found in output.")
                print("RAW OUTPUT:", raw_output)
                return {}

        except Exception as e:
            print("JSON PARSE ERROR:", e)
            print("RAW OUTPUT:", raw_output)
            return {}

    def write_mail(self, job, links):
        prompt = PromptTemplate.from_template("""
You are Mohan, a Business Development Executive at AtliQ, a software and AI services company.

JOB DESCRIPTION:
{job_description}

PORTFOLIO LINKS:
{link_list}

Write a professional cold email to the hiring company explaining how AtliQ can help them solve their needs with skilled engineers and AI solutions.
Include the portfolio links as proof of work.
No preamble.
""")
        chain = prompt | self.llm

        # FIX: Serialize job dict to a clean string before passing
        response = chain.invoke({
            "job_description": json.dumps(job, indent=2),
            "link_list": "\n".join(
                [item.get("links", "") for item in links if isinstance(item, dict)]
            )
        })

        return response.content
