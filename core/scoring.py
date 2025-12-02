# core/scoring.py
from typing import List, Dict, Any, Set
from .matching import match_skills_accurately, canon

def _to_groups(required_skills: List) -> List[Set[str]]:
    """
    Biến must_have_skills thành danh sách group:
    - 'nodejs'                      -> {'nodejs'}
    - ['mysql','postgresql','sql']  -> {'mysql','postgresql','sql'}
    Lưu ý: mọi token đều qua canon() để đồng nhất.
    """
    groups: List[Set[str]] = []
    for item in (required_skills or []):
        if isinstance(item, list):
            g = {canon(x) for x in item if canon(x)}
            if g:
                groups.append(g)
        else:
            c = canon(str(item))
            if c:
                groups.append({c})
    return groups

def compute_score_all_must_groups(
    required_skills: List,          # có thể chứa list lồng (nhóm any-of)
    candidate_skills: List[str],
    project_skills: List[str],
) -> Dict[str, Any]:
    """
    All‑must (có nhóm any-of):
    - Mỗi group là 1 điều kiện bắt buộc.
    - Group thỏa nếu ứng viên có ÍT NHẤT 1 kỹ năng trong group (cand hoặc project_skills).
    - Điểm = 100 - (số group thiếu / tổng group) * 100
    - matched_skills = tập kỹ năng cand đã khớp (giao với các group).
    - missing_* = tên nhóm thiếu (ghép bằng '|').
    """
    cand = {canon(s) for s in (candidate_skills or []) if canon(s)}
    proj = {canon(s) for s in (project_skills or []) if canon(s)}
    groups = _to_groups(required_skills)

    if not groups:
        return {
            "score_total": 100,
            "matched_skills": [],
            "missing_skills": [],
            "missing_must_have": [],
            "status": "eligible",
            "explanations": [],
        }

    matched_tokens: Set[str] = set()
    missing_group_labels: List[str] = []

    for g in groups:
        # thỏa nếu có bất kỳ token nào thuộc group
        hit = (cand & g) or (proj & g)
        if hit:
            matched_tokens.update(hit)
        else:
            # nhãn hiển thị dạng "mysql|postgresql|mongodb"
            missing_group_labels.append("|".join(sorted(g)))

    total_req = len(groups)
    missing_cnt = len(missing_group_labels)
    score_total = max(0, round(100 - (missing_cnt / total_req) * 100))

    return {
        "score_total": score_total,
        "matched_skills": sorted(matched_tokens),
        "missing_skills": missing_group_labels,       # đồng bộ UI (lý do không phù hợp)
        "missing_must_have": missing_group_labels,    # đồng bộ field backend
        "status": "eligible" if missing_cnt == 0 else "not_eligible",
        "explanations": [] if missing_cnt else [f"Đủ yêu cầu ({total_req - missing_cnt}/{total_req})"],
    }

def compute_score_all_must_flat(
    jd_text: str,
    required_skills: List[str],     # danh sách phẳng
    candidate_skills: List[str],
    project_skills: List[str],
) -> Dict[str, Any]:
    """
    All‑must phẳng (không nhóm):
    - matched/missing dựa trên match_skills_accurately (đã canon + tránh false positive).
    - Điểm = 100 - (số thiếu / tổng) * 100.
    """
    # matched/missing theo required phẳng
    matched, missing, _cov = match_skills_accurately(candidate_skills, required_skills, project_skills)

    total_req = len({canon(s) for s in required_skills if canon(s)})
    missing_cnt = len(missing)
    score_total = 100 if total_req == 0 else max(0, round(100 - (missing_cnt / total_req) * 100))

    return {
        "score_total": score_total,
        "matched_skills": sorted(set(matched)),
        "missing_skills": sorted(set(missing)),
        "missing_must_have": sorted(set(missing)),
        "status": "eligible" if missing_cnt == 0 else "not_eligible",
        "explanations": [] if missing_cnt else [f"Đủ yêu cầu ({len(matched)}/{total_req})"],
    }

def _has_group_structure(must_have_skills: List) -> bool:
    """
    Nhận biết must_have_skills có chứa list lồng (nhóm any-of) hay không.
    """
    if not isinstance(must_have_skills, list):
        return False
    return any(isinstance(x, list) for x in must_have_skills)

def compute_score(
    jd_text: str,
    must_have_skills: List,         # có thể là list phẳng hoặc list lồng
    nice_to_have_skills: List[str], # bỏ qua theo triết lý simplify
    candidate_skills: List[str],
    project_skills: List[str],
) -> Dict[str, Any]:
    """
    API chính (giữ nguyên signature cho code cũ):
    - Nếu must_have_skills có list lồng -> all‑must theo nhóm any-of.
    - Nếu không -> all‑must phẳng.
    - nice_to_have_skills: bỏ qua (đơn giản hóa).
    """
    try:
        if _has_group_structure(must_have_skills):
            return compute_score_all_must_groups(
                must_have_skills, candidate_skills, project_skills
            )
        # phẳng
        req_flat = [canon(s) for s in (must_have_skills or []) if canon(s)]
        return compute_score_all_must_flat(
            jd_text, req_flat, candidate_skills, project_skills
        )
    except Exception as e:
        # fallback an toàn
        return {
            "score_total": 0,
            "matched_skills": [],
            "missing_skills": [str(e)],
            "missing_must_have": [str(e)],
            "status": "not_eligible",
            "explanations": ["Scoring error"],
        }