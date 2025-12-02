from typing import Dict, Any, Optional, List
import os, tempfile, requests

from core.parsers import (
    extract_text_from_pdf,
    extract_skills_list,
    extract_skills_from_projects,
    extract_project_names,
    extract_name,
)
from core.scoring import compute_score


def _download_to_temp(url: str) -> str:
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    fd, path = tempfile.mkstemp(suffix=".pdf")
    with os.fdopen(fd, "wb") as f:
        f.write(r.content)
    return path


def parse_cv(
    resume_url: Optional[str] = None, file_path: Optional[str] = None
) -> Dict[str, Any]:
    if not (resume_url or file_path):
        raise ValueError("resume_url or file_path is required")
    local = file_path or _download_to_temp(resume_url)

    text = extract_text_from_pdf(local, max_pages=3)
    name = extract_name(text)
    skills = extract_skills_list(text)
    proj_skills = extract_skills_from_projects(text)
    proj_names = extract_project_names(text)

    if resume_url and not file_path:
        try:
            os.remove(local)
        except:
            pass

    return {
        "full_name": name,
        "skills": sorted(set(skills)),
        "project_skills": sorted(set(proj_skills)),
        "projects": proj_names,
        "raw_text_len": len(text or ""),
    }


def score_match(
    jd_text: str,
    must_have_skills: List[str],
    nice_to_have_skills: List[str],
    resume_url: Optional[str] = None,
    file_path: Optional[str] = None,
) -> Dict[str, Any]:
    parsed = parse_cv(resume_url=resume_url, file_path=file_path)
    cand_skills = sorted(
        set((parsed["skills"] or []) + (parsed["project_skills"] or []))
    )
    result = compute_score(
        jd_text,
        must_have_skills or [],
        nice_to_have_skills or [],
        cand_skills,
        parsed["project_skills"],
    )
    result.update({"parsed": parsed})
    return result
