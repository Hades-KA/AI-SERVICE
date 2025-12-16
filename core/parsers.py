from typing import List, Optional, Set
import pdfplumber
import re
import unicodedata

# ================== CẤU HÌNH & TỪ ĐIỂN ==================

# Các từ khóa để loại trừ khi bắt tên (tránh bắt nhầm tiêu đề)
IGNORE_NAME_KEYWORDS = {
    "CURRICULUM VITAE", "RESUME", "CV", "PROFILE", "INFORMATION", 
    "CONTACT", "SUMMARY", "OBJECTIVE", "EDUCATION", "EXPERIENCE",
    "WORK", "SKILL", "PROJECT", "LANGUAGE", "CERTIFICATE", "AWARD",
    "INTEREST", "REFERENCE", "ACTIVITIES", "ACHIEVEMENT", "PERSONAL",
    "THÔNG TIN", "LIÊN HỆ", "MỤC TIÊU", "HỌC VẤN", "KINH NGHIỆM",
    "KỸ NĂNG", "DỰ ÁN", "NGOẠI NGỮ", "CHỨNG CHỈ", "GIẢI THƯỞNG",
    "SỞ THÍCH", "NGƯỜI THAM CHIẾU", "HOẠT ĐỘNG", "THÀNH TÍCH"
}

# Danh sách kỹ năng phổ biến (Giữ nguyên của bạn)
COMMON_SKILLS = [
    # ... (Copy toàn bộ list COMMON_SKILLS dài ngoằng của bạn vào đây) ...
    # Ngôn ngữ lập trình
    "javascript","typescript","python","java","c","c++","c#","go","golang","php","ruby",
    "swift","kotlin","scala","rust","dart","r","matlab","sql","pl/sql","bash","shell","powershell","objective-c","vb.net","perl","lua",
    # Frontend
    "html","css","sass","scss","less",
    "react","reactjs","redux","redux toolkit","react query","nextjs",
    "vue","vuejs","nuxt","angular","angularjs","rxjs",
    "vite","webpack","babel","jquery",
    "tailwind","tailwindcss","bootstrap","material ui","ant design","chakra ui","storybook",
    "three.js","d3.js","chartjs","echarts",
    # Backend
    "nodejs","node.js","express","expressjs","nestjs","fastify","koa","hapi",
    "spring","spring boot","spring mvc","spring security","hibernate","jpa",
    "asp.net","asp.net core",".net",".net core","laravel","symfony","django","flask","fastapi","ruby on rails","rails","gin","beego","fiber",
    "grpc","rest","rest api","restful api","soap","graphql","apollo",
    "microservices","serverless","socket.io","websocket","oauth2","jwt","openapi","swagger","api gateway",
    # Mobile
    "android","jetpack compose","ios","react native","flutter","xamarin","ionic","cordova",
    # DevOps / SRE / Platform
    "linux","ubuntu","centos","debian","bash scripting","shell scripting","powershell scripting",
    "docker","docker compose","kubernetes","k8s","helm","istio","argo cd","tekton","openshift",
    "jenkins","gitlab ci","github actions","circleci","travis ci","ci/cd","cicd",
    "terraform","pulumi","ansible","chef","puppet","packer",
    "nginx","apache","tomcat","haproxy","traefik",
    "consul","vault",
    "prometheus","grafana","elk","elasticsearch","logstash","kibana","filebeat","metricbeat",
    "datadog","new relic","splunk","sonarqube","sentry","cloudwatch","cloudtrail","loki","tempo","jaeger","zipkin",
    "kafka","rabbitmq","activemq","redis","memcached","etcd","zookeeper","minio","log4j",
    # Cloud
    "aws","amazon web services","ec2","s3","rds","iam","lambda","eks","ecs","ecr","cloudfront","route 53",
    "azure","gcp","google cloud","firebase","heroku","digitalocean","linode","vultr",
    # Database / Storage / Big Data
    "mysql","mariadb","postgresql","sql server","oracle","sqlite",
    "mongodb","cassandra","couchdb","dynamodb","snowflake","redshift","bigquery",
    "hive","hbase","clickhouse",
    # Data / AI / ML
    "pandas","numpy","scikit-learn","sklearn","tensorflow","keras","pytorch","xgboost","lightgbm","catboost",
    "opencv","nlp","spacy","nltk","gensim","transformers","hugging face","langchain",
    "mlflow","airflow","dbt","spark","pyspark","hadoop","mapreduce","delta lake","databricks","feast","dvc",
    "jupyter","matplotlib","seaborn","plotly","bokeh","power bi","tableau","looker","superset",
    # QA / Testing
    "manual testing","manual tester","automation testing","automation tester",
    "qa","qc","quality assurance","test case","test plan","unit test","integration test","e2e test",
    "selenium","cypress","playwright","webdriverio","puppeteer",
    "jest","mocha","chai","junit","testng","pytest","robot framework",
    "postman","soapui","jmeter","locust","k6","cucumber","gherkin","allure",
    # Security
    "owasp","penetration testing","pentest","burp suite","nessus","wireshark","nmap","siem","ids","ips","waf","threat modeling",
    # PM / Agile / Tools
    "scrum","kanban","agile","jira","confluence","trello","asana","monday.com",
    "git","github","gitlab","bitbucket","svn",
    "maven","gradle","npm","yarn","pnpm","eslint","prettier",
]

# Chuẩn hóa kỹ năng (Canonicalization)
CANONICAL_SKILL_MAP = {
    "rest": "rest api", "restful api": "rest api",
    "nodejs": "nodejs", "node.js": "nodejs",
    "expressjs": "express",
    ".net": "asp.net core", ".net core": "asp.net core", "asp.net": "asp.net core",
    "reactjs": "react", "react.js": "react",
    "vuejs": "vue", "vue.js": "vue",
    "angularjs": "angular",
    "k8s": "kubernetes",
    "aws": "amazon web services",
    "golang": "go"
}

# Suy luận kỹ năng (Implication)
SKILL_IMPLICATIONS = {
    "react": ["javascript", "html", "css"],
    "vue": ["javascript", "html", "css"],
    "angular": ["javascript", "html", "css", "typescript"],
    "spring boot": ["java", "spring"],
    "asp.net core": ["c#", "asp.net"],
    "django": ["python"], "flask": ["python"], "fastapi": ["python"],
    "laravel": ["php"],
    "flutter": ["dart"],
    "react native": ["javascript", "react"],
    "sql server": ["sql"], "postgresql": ["sql"], "mysql": ["sql"]
}

# ================== HÀM HỖ TRỢ ==================

def normalize_skill(s: str) -> str:
    """Chuẩn hoá tên kỹ năng về 1 dạng thống nhất."""
    s = s.strip().lower()
    return CANONICAL_SKILL_MAP.get(s, s)

def expand_with_implications(skills: List[str]) -> List[str]:
    """Tự động thêm các skill cơ bản được hàm ý."""
    expanded = set(skills)
    for s in skills:
        base = normalize_skill(s)
        for implied in SKILL_IMPLICATIONS.get(base, []):
            expanded.add(implied)
    return sorted({normalize_skill(x) for x in expanded})

def _is_valid_name_line(line: str) -> bool:
    """Kiểm tra một dòng có khả năng là tên người không."""
    line_upper = line.upper()
    
    # 1. Bỏ qua nếu chứa từ khóa loại trừ
    if any(kw in line_upper for kw in IGNORE_NAME_KEYWORDS):
        return False
    
    # 2. Tên không được chứa số hoặc ký tự lạ (trừ dấu chấm/gạch nối cho tên tây)
    if any(c.isdigit() for c in line) or re.search(r"[!@#$%^&*()_+={}\[\]|\\;\"<>/?]", line):
        return False
        
    # 3. Tên thường có 2-5 từ
    words = line.split()
    if not (2 <= len(words) <= 6):
        return False
        
    return True

# ================== HÀM CHÍNH ==================

def extract_text_from_pdf(file_path: str, max_pages: Optional[int] = 3) -> str:
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            pages = pdf.pages if max_pages is None else pdf.pages[:max_pages]
            for page in pages:
                t = page.extract_text() or ""
                text += t + "\n"
    except Exception:
        return ""
    return text.strip()

def extract_name(text: str) -> str:
    """
    Trích xuất tên ứng viên sử dụng Heuristic đa tầng.
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if not lines:
        return "Không rõ"

    # Chiến thuật 1: Tìm label tường minh (Name: ...)
    for line in lines[:20]:
        match = re.search(r"^(Name|Full Name|Họ và tên|Họ tên|Họ & Tên)\s*[:\-\.]+(.*)", line, re.IGNORECASE)
        if match:
            candidate = match.group(2).strip()
            if _is_valid_name_line(candidate):
                return candidate.title()

    # Chiến thuật 2: Tìm dòng viết hoa toàn bộ (UPPERCASE) ở đầu trang
    # (Thường tên ứng viên được viết to, in hoa ở ngay đầu)
    for line in lines[:5]:
        if line.isupper() and _is_valid_name_line(line):
            return line.title()

    # Chiến thuật 3: Tìm dòng Title Case (Viết Hoa Chữ Cái Đầu)
    for line in lines[:5]:
        if line.istitle() and _is_valid_name_line(line):
            return line

    return "Ứng viên"

def extract_skills_list(text: str) -> List[str]:
    t = text.lower()
    found: List[str] = []
    
    # Quét từ điển
    for s in COMMON_SKILLS:
        # Dùng regex biên từ (\b) để tránh bắt nhầm (ví dụ 'r' trong 'android')
        if len(s) <= 2: # Với từ ngắn (C, R, Go)
            if re.search(rf"\b{re.escape(s)}\b", t):
                found.append(s)
        else:
            if s in t:
                found.append(s)

    # Chuẩn hoá
    normalized = []
    for s in found:
        ns = normalize_skill(s)
        if ns not in normalized:
            normalized.append(ns)

    # Suy luận
    return expand_with_implications(normalized)

def extract_present_skills(text: str) -> List[str]:
    return extract_skills_list(text)

def extract_skills_from_projects(text: str) -> List[str]:
    lines = text.splitlines()
    out = set()
    for line in lines:
        l = line.lower()
        if any(kw in l for kw in ["tech stack","technology","tools","framework","sử dụng","environment","library","ngôn ngữ","stack","kỹ thuật"]):
            parts = re.split(r"[:\-]", line, maxsplit=1)
            if len(parts) > 1:
                items = re.split(r"[,/•;|]", parts[1])
                for it in items:
                    it = it.strip(" -•()").lower()
                    if 1 < len(it) <= 40:
                        out.add(it)
        else:
            # Fallback: Quét lại common skills trong dòng đó
            for s in COMMON_SKILLS:
                if s in l:
                    out.add(s)
    
    base_skills = list(out)
    return expand_with_implications(base_skills)

def extract_project_names(text: str) -> List[str]:
    names = []
    for raw in text.splitlines():
        line = raw.strip()
        if re.match(r"^(project\s*\d*|dự án|project name|tên dự án)\s*[:\-]", line, re.I):
            name = re.split(r"[:\-]", line, maxsplit=1)[-1].strip()
            if 3 < len(name) < 80:
                names.append(name)
        elif (3 < len(line) < 80 and not any(k in line.lower() for k in ["experience","project","work"]) and line[:1].isupper()):
            # Logic loại trừ tiêu đề (áp dụng lại bộ IGNORE_NAME_KEYWORDS)
            if not any(kw in line.upper() for kw in IGNORE_NAME_KEYWORDS):
                names.append(line)
                
    # Unique giữ thứ tự
    seen, res = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            res.append(n)
    return res
