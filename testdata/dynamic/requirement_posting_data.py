import datetime
import random


class TestData:

    JOB_TITLES = [
        "Software Engineer", "QA Engineer", "Backend Developer",
        "Frontend Developer", "DevOps Engineer", "Data Analyst",
        "Project Manager", "Automation Tester", "Cloud Engineer", "Business Analyst"
    ]

    SKILLS = [
        "Python", "Java", "Selenium", "SQL", "React",
        "AWS", "Docker", "Kubernetes", "API Testing", "Jenkins"
    ]

    WORDS = [
        "development", "testing", "automation", "design", "analysis",
        "integration", "deployment", "scalability", "performance", "security"
    ]

    @staticmethod
    def get_unique_job_title():
        return f"{random.choice(TestData.JOB_TITLES)}_{datetime.datetime.now().strftime('%d-%m-%H:%M')}"

    @staticmethod
    def get_rate(min_val=106, max_val=150):
        return str(random.randint(min_val, max_val))

    @staticmethod
    def get_skills(count=3):
        return ", ".join(random.sample(TestData.SKILLS, count))

    @staticmethod
    def get_duration(min_val=6, max_val=12):
        return str(random.randint(min_val, max_val))

    @staticmethod
    def get_positions(min_val=1, max_val=2):
        return str(random.randint(min_val, max_val))

    @staticmethod
    def get_job_description(job_title: str = "Software Engineer", skills: str = "Java, AWS, SQL"):
        return (
            f"Role Overview:\n"
            f"We are seeking an experienced {job_title} to join our client's engineering team and "
            f"deliver scalable, high-reliability enterprise applications in an agile environment.\n\n"
            f"Key Responsibilities:\n"
            f"- Design, develop, test, and deploy production-grade solutions using {skills}.\n"
            f"- Collaborate with cross-functional product, QA, and DevOps teams to refine requirements and architecture.\n"
            f"- Perform code reviews, troubleshoot production issues, and ensure high test coverage and performance.\n"
            f"- Maintain clear technical documentation and follow CI/CD best practices.\n\n"
            f"Required Qualifications:\n"
            f"- 5+ years of hands-on experience in software development, testing, and system integration.\n"
            f"- Strong proficiency with {skills} and modern cloud/enterprise tooling.\n"
            f"- Excellent communication, problem-solving, and stakeholder collaboration skills."
        )

    @staticmethod
    def get_additional_info(job_term: str = "Contract", duration: str | None = None):
        duration_text = f" for an initial {duration}-month engagement" if duration else ""
        return (
            f"Engagement Type: {job_term}{duration_text} (Remote).\n"
            f"Interview Process: Initial screening followed by technical client interview (Tel/Skype + F2F).\n"
            f"Submission Notes: Please include updated resume, visa status, availability to start, "
            f"and confirmed bill rate with all candidate submissions."
        )

    @staticmethod
    def get_description(max_chars=250):
        text = " ".join(random.choices(TestData.WORDS, k=40))
        return text[:max_chars]

    JOB_TERMS = ["Contract", "Contract-to-Hire", "Permanent"]

    @staticmethod
    def generate_requirement_data():
        job_title = TestData.get_unique_job_title()
        job_term = random.choice(TestData.JOB_TERMS)
        skills = TestData.get_skills()
        duration = TestData.get_duration() if job_term in ("Contract", "Contract-to-Hire") else None
        data = {
            "job_title": job_title,
            "job_term": job_term,
            "rate": TestData.get_rate(),
            "skills": skills,
            "positions": TestData.get_positions(),
            "job_description": TestData.get_job_description(job_title, skills),
            "additional_info": TestData.get_additional_info(job_term, duration),
        }
        if duration:
            data["duration"] = duration
        return data

    @staticmethod
    def generate_public_listing_data():
        return {
            "application_deadline_days": "15",
            "primary_location": "Remote (US)",
            "work_model": "Remote",
            "work_model_description": "100% remote role with flexible collaboration hours.",
            "salary_min": "110000",
            "salary_max": "145000",
            "equity_description": "Eligible for annual performance bonus.",
            "verified_employer": True,
            "referral_milestone_days": "90",
            "referral_description": "Referral bonus paid after 90 days of candidate joining.",
        }