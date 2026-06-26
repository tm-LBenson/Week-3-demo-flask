from flask import Flask
from flask_cors import CORS
import requests
import feedparser
app = Flask(__name__)
CORS(app, origins=["*"])

ARXIV_URL = "http://export.arxiv.org/api/query?search_query=all:electron&start=0&max_results=10"

@app.get("/")
def home():
  return {"message": "Welcome to the docs app!"}


@app.get("/health")
def health():
  return {"status": "ok"}



@app.get("/api/papers")
def get_papers():
  res = requests.get(ARXIV_URL, timeout=10) # gets data from another API
  feed = feedparser.parse(res.text)

  papers = []
  for entry in feed.entries:
    paper = {
      "id": entry.get("id", ""),
      "title": entry.get("title", ""),
      "summary": entry.get("summary", ""),
      "link": entry.get("link", "")
    }
    papers.append(paper)
  return {"papers": papers}

def clean_text(text):
  return " ".join(text.split())

