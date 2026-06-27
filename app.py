from flask import Flask, request
from dotenv import load_dotenv
from flask_cors import CORS
import requests #works like fetch() from JS
import os
import feedparser
app = Flask(__name__)
load_dotenv()


CORS(app, origins=["*"])

ARXIV_URL = "http://export.arxiv.org/api/query"
DEFAULT_LIMIT=5
MAX_LIMIT=10

def build_params(search_term, limit):
  return {
    "search_query": search_term,
    "start": 0,
    "max_results": limit
    }

def get_authors(entry):
  authors = []

  allAuthors = entry.get("authors", [])
  for author in allAuthors:
    name = author.get("name", "")
    if name:
      authors.append(name)
  return authors

@app.get("/")
def home():
  return {"message": "Welcome to the docs app!"}


@app.get("/health")
def health():
  return {"status": "ok"}


@app.get("/api/papers")
def get_papers():

  search_term = request.args.get("search", "").strip()
  limit_text = request.args.get("limit", str(DEFAULT_LIMIT)).strip()

  if not search_term:
    return {"error": "Search term is a required field."}, 400

  try:
    limit = int(limit_text)
  except ValueError:
    return {"error": "Limit must be a number"}, 400
  limit = min(max(limit, 1), MAX_LIMIT)

  params = build_params(search_term, limit)
  res = requests.get(ARXIV_URL, timeout=10, params=params) # gets data from another API
  feed = feedparser.parse(res.text)

  papers = []
  for entry in feed.entries:
    paper = {
      "id": entry.get("id", ""),
      "title": entry.get("title", ""),
      "summary": entry.get("summary", ""),
      "link": entry.get("link", ""),
      "authors": get_authors(entry)
    }
    papers.append(paper)
  return {"papers": papers, "searched_for": search_term, "count": len(papers)}

def clean_text(text):
  return " ".join(text.split())

