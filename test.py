from chains import Chain

# Paste a real job description as plain text
sample_job = """
We are looking for a Python Backend Developer with 3+ years of experience.

Requirements:
- Strong proficiency in Python and Django or FastAPI
- Experience with PostgreSQL and Redis
- Familiarity with AWS or GCP cloud services
- Knowledge of REST API design
- Experience with Docker and Kubernetes is a plus

Responsibilities:
- Build and maintain scalable backend services
- Collaborate with frontend and DevOps teams
- Write clean, well-tested code

Location: Remote
Salary: Competitive
"""

chain = Chain()
result = chain.extract_jobs(sample_job)
print("RESULT:", result)