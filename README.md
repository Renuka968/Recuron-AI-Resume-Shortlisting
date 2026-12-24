# Candidate Atlas

A local-first resume shortlisting workspace built with Streamlit.

## Access the project

The project is publicly available on GitHub:

https://github.com/Renuka968/Recuron-AI-Resume-Shortlisting

Anyone can view the source, download a ZIP of the repository, or clone it:

```powershell
git clone https://github.com/Renuka968/Recuron-AI-Resume-Shortlisting.git
cd Recuron-AI-Resume-Shortlisting
```

No GitHub account is required to download or clone the public repository.

## Features

- Parse PDF and DOCX resumes
- Compare explicit resume evidence with a configurable role brief
- Rank candidates by required skills, preferred skills, and experience
- Filter and search ranked candidates
- Review resume evidence in the app
- Download the shortlist as CSV

## Run locally

Requires Python 3.11 or newer and Git.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address shown by Streamlit, usually:

http://localhost:8501

The app starts with synthetic demo evidence. Upload PDF or DOCX resumes to replace the demo candidates.

## Use cases

- Recruiters can compare resumes against a specific role brief.
- Hiring teams can identify candidates with strong required-skill coverage.
- Small organizations can shortlist candidates without sending resume files to an external AI service.
- Developers can use the project as a Streamlit resume-processing example.
- Candidates or instructors can test the parser and ranking logic with sample files.

## Problems it solves

- Converts PDF and DOCX resumes into searchable text.
- Makes skill and experience evidence visible instead of relying on a single subjective impression.
- Separates required and preferred skills so gaps are easy to identify.
- Provides a consistent score and ranking for a configured role.
- Keeps resume processing local to the user's machine.
- Exports the ranked shortlist to CSV for further review.

The score is evidence-based and should support, not replace, human hiring decisions.

## Command-line ranking

```powershell
.\.venv\Scripts\python.exe main.py resumes
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
