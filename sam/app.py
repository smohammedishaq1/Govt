from flask import Flask, render_template, request
import json
import os

app = Flask(__name__)

# Load job dataset from JSON file
def load_jobs():
    with open(os.path.join(os.path.dirname(__file__), 'jobs.json'), 'r') as f:
        return json.load(f)

jobs = load_jobs()

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    # Get form data
    education = request.form.get('education', '').strip()
    skills_str = request.form.get('skills', '').strip()
    user_skills = [skill.strip().lower() for skill in skills_str.split(',') if skill.strip()]
    sector = request.form.get('sector', '').strip().lower()
    location = request.form.get('location', '').strip().lower()

    # Score jobs and track matches
    scored_jobs = []
    for job in jobs:
        score = 0
        matched_skills = []
        sector_matched = False
        location_matched = False

        # Skill matches: +1 per matching skill
        job_skills_lower = [s.lower() for s in job['required_skills']]
        matched_skills = [us for us in user_skills if us in job_skills_lower]
        score += len(matched_skills)

        # Only include jobs with at least one skill match
        if not matched_skills:
            continue

        # Sector match: +3 if partial match
        job_sector_lower = job['sector'].lower()
        if sector and (sector in job_sector_lower or job_sector_lower in sector):
            score += 3
            sector_matched = True

        # Location match: +2 if partial match
        job_location_lower = job['location'].lower()
        if location and (location in job_location_lower or job_location_lower in location):
            score += 2
            location_matched = True

        # Combine job data with score and matches
        job_with_score = job.copy()
        job_with_score['score'] = score
        job_with_score['matched_skills'] = matched_skills
        job_with_score['sector_matched'] = sector_matched
        job_with_score['location_matched'] = location_matched
        scored_jobs.append(job_with_score)

    # Sort by score descending and get top 5
    scored_jobs.sort(key=lambda x: x['score'], reverse=True)
    top_jobs = scored_jobs[:5]

    # Pass combined job data with matches to template
    return render_template('results.html', jobs=top_jobs)

if __name__ == '__main__':
    app.run(debug=True)