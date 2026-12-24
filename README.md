# Candidate Atlas

A local-first resume shortlisting workspace built with Streamlit.

## Features

- Parse PDF and DOCX resumes
- Compare explicit resume evidence with a configurable role brief
- Rank candidates by required skills, preferred skills, and experience
- Filter and search ranked candidates
- Review resume evidence in the app
- Download the shortlist as CSV

## Run locally

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The app starts with synthetic demo evidence. Upload PDF or DOCX resumes to replace the demo candidates.

## Command-line ranking

```powershell
.\.venv\Scripts\python.exe main.py resumes
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
