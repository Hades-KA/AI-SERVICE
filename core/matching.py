from typing import List, Tuple
import unicodedata, re
from rapidfuzz import fuzz

# Tránh match sai (2 chiều)
FALSE_POSITIVES = {
    ("java", "javascript"), ("javascript", "java"),
    ("c", "c++"), ("c++", "c"),
    ("c", "c#"),  ("c#", "c"),
    ("css", "scss"), ("scss", "css"),   # optional: hay dính
}

# Giữ token ngắn quan trọng
KEEP_SHORT = {"git", "aws", "sql"}

# Đồng nghĩa/canonical
SYN = {
    # DevOps
    "kubernetes": ["k8s"],
    "cicd": ["ci/cd","ci cd","ci-cd","continuous integration","continuous delivery",
             "pipeline","github actions","gitlab ci","jenkins pipeline"],
    "aws": ["amazon web services","aws cloud","ec2","s3","iam"],
    "git": ["github","gitlab","bitbucket","git flow","git-flow"],

    # Backend/Frontend
    "nodejs": ["node.js","node js"],
    "express": ["expressjs","express js"],
    "react": ["reactjs","react js","react.js"],

    # Database tổng quát
    "database": ["mongodb","mysql","postgresql","sql server","oracle","sql"],
}

def _normalize_text(s: str) -> str:
    t = unicodedata.normalize("NFKD", (s or "")).encode("ASCII","ignore").decode("utf-8")
    t = t.lower()
    t = t.replace("node.js","nodejs").replace("express.js","expressjs").replace("react.js","reactjs")
    t = re.sub(r"[^a-z0-9+.#/\-\s]", " ", t)  # giữ /- cho 'ci/cd'
    return re.sub(r"\s+"," ",t).strip()

def canon(skill: str) -> str:
    t = _normalize_text(skill)
    for k, arr in SYN.items():
        if t == k:
            return k
        if any(a in t for a in arr):
            return k
    if len(t) < 3 and t not in KEEP_SHORT:
        return ""
    return t

def _is_false_positive(expected: str, candidate: str) -> bool:
    e, c = canon(expected), canon(candidate)
    return (e, c) in FALSE_POSITIVES

def match_skills_accurately(
    candidate_skills: List[str], expected_skills: List[str], project_skills: List[str]
) -> Tuple[List[str], List[str], float]:
    # Canonical hóa + loại rỗng
    cand = [x for x in {canon(s) for s in candidate_skills} if x]
    exp  = [x for x in {canon(s) for s in expected_skills} if x]
    proj = [x for x in {canon(s) for s in project_skills} if x]

    matched = []
    for e in exp:
      for c in cand:
        if _is_false_positive(e, c):
            continue
        # CHỐT QUY TẮC:
        #  - Chỉ chấp nhận bằng nhau
        #  - Hoặc fuzzy rất cao (>= 85) để cover sai chính tả nhẹ (không cover 'java' ~ 'javascript')
        #  - KHÔNG dùng "c in e" hay "e in c" (gây dính 'java' vs 'javascript')
        if e == c or fuzz.ratio(e, c) >= 85:
            matched.append(e)
            break

    matched = list(set(matched))
    missing = [s for s in exp if s not in matched and s not in proj]
    coverage = round(len(matched) / len(exp) * 100, 2) if exp else 0.0
    return matched, missing, coverage