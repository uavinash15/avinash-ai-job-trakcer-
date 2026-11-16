import re

CANDIDATE_SKILLS = {
    'python': 10, 'sql': 8, 'r': 5,
    'scikit-learn': 8, 'xgboost': 6, 'lightgbm': 5, 'tensorflow': 8, 'keras': 6, 'onnx': 4, 'hugging face': 8,
    'machine learning': 10, 'deep learning': 8, 'gru': 5, 'lstm': 5, 'neural networks': 8,
    'nlp': 10, 'bert': 8, 'tf-idf': 4, 'sentiment analysis': 5, 'text classification': 5,
    'generative ai': 10, 'llms': 10, 'rag': 8, 'prompt engineering': 8, 'faiss': 5,
    'pandas': 6, 'numpy': 6, 'matplotlib': 4, 'seaborn': 4,
    'streamlit': 5, 'fastapi': 6, 'flask': 5,
    'data analysis': 8, 'feature engineering': 8, 'statistical analysis': 6,
    'regression': 5, 'classification': 5, 'clustering': 5, 'k-means': 4, 'dbscan': 3, 'pca': 4,
    'hypothesis testing': 6, 'a/b testing': 6, 'time-series forecasting': 6,
    'git': 4, 'github': 4, 'jupyter': 3, 'google colab': 3,
    'rest api': 5, 'json': 3, 'xml': 2, 'postman': 3, 'soapui': 2,
    'agile': 4, 'scrum': 4,
    'fintech': 5, 'data integrity': 4,
    # QA & Automation skills (Cognizant QA background)
    'selenium': 7, 'pytest': 7, 'manual testing': 6, 'automation testing': 8,
    'api testing': 7, 'sdet': 8, 'jira': 5, 'regression testing': 6,
    'test automation': 8, 'software testing': 6
}

TARGET_ROLES = [
    'data scientist', 'ml engineer', 'ai engineer', 'python developer',
    'nlp engineer', 'genai engineer', 'data analyst',
    # QA & Automation target roles
    'qa automation', 'sdet', 'automation test', 'software test engineer',
    'qa engineer', 'quality assurance', 'api test', 'test engineer', 'testing engineer'
]

def calculate_match_score(job_title: str, job_description: str) -> int:
    text = (job_title + ' ' + job_description).lower()
    
    score = 0
    # Give a massive base score just for the title matching your target roles
    title_lower = job_title.lower()
    for role in TARGET_ROLES:
        if role in title_lower:
            score += 65  # Base score of 65% just for being the right title!
            break
            
    for skill, weight in CANDIDATE_SKILLS.items():
        if re.search(r'\b' + re.escape(skill) + r'\b', text):
            score += weight
            
    # Assuming 25 points from skills is a perfect match (most JDs don't list everything)
    # The title gives 65, so 65 + 25 = 90. 
    # If they hit 35 points in skills, they get 100%.
    
    percentage = score
    if percentage > 100:
        percentage = 100
        
    return percentage
