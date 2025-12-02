from typing import List, Optional
import pdfplumber
import re

def extract_text_from_pdf(file_path: str, max_pages: Optional[int] = 3) -> str:
    """
    Đọc text từ PDF.
    - max_pages=None để đọc toàn bộ; mặc định 3 (tương thích code cũ).
    """
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            pages = pdf.pages if max_pages is None else pdf.pages[:max_pages]
            for page in pages:
                t = page.extract_text() or ""
                text += t + "\n"
    except Exception:
        # giữ an toàn: nếu lỗi thì trả rỗng (tránh crash)
        return ""
    return text.strip()

def extract_name(text: str) -> str:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    # 1) Dòng có "Name/Tên:"
    for line in lines[:10]:
        if re.search(r"(Name|Tên)\s*:", line, re.I):
            return line.split(":", 1)[-1].strip()
    # 2) Dòng đầu có thể là tên (không số, 2-5 từ)
    for line in lines[:10]:
        parts = line.split()
        if 2 <= len(parts) <= 5 and not any(ch.isdigit() for ch in line):
            return line.strip()
    return "Không rõ"

# ================== KHO TỪ KHOÁ KỸ NĂNG RỘNG ==================

COMMON_SKILLS = [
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

def extract_skills_list(text: str) -> List[str]:
    """
    Dò kỹ năng xuất hiện trong text theo danh sách COMMON_SKILLS.
    """
    t = text.lower()
    found = []
    for s in COMMON_SKILLS:
        if s in t and s not in found:
            found.append(s)
    return found

def extract_present_skills(text: str) -> List[str]:
    return extract_skills_list(text)

def extract_skills_from_projects(text: str) -> List[str]:
    """
    Dò thêm kỹ năng ở vùng mô tả dự án/tech stack/tools…
    """
    lines = text.splitlines()
    out = set()
    for line in lines:
        l = line.lower()
        if any(
            k in l
            for k in [
                "tech stack","technology","tools","framework","sử dụng","environment","library","ngôn ngữ","stack","kỹ thuật"
            ]
        ):
            parts = re.split(r"[:\-]", line, maxsplit=1)
            if len(parts) > 1:
                items = re.split(r"[,/•;|]", parts[1])
                for it in items:
                    it = it.strip(" -•()").lower()
                    if 1 < len(it) <= 40:
                        out.add(it)
        else:
            for s in COMMON_SKILLS:
                if s in l:
                    out.add(s)
    return sorted(out)

def extract_project_names(text: str) -> List[str]:
    names = []
    for raw in text.splitlines():
        line = raw.strip()
        # "Project: Tên", "Dự án: Tên" …
        if re.match(r"^(project\s*\d*|dự án|project name|tên dự án)\s*[:\-]", line, re.I):
            name = re.split(r"[:\-]", line, maxsplit=1)[-1].strip()
            if 3 < len(name) < 80:
                names.append(name)
        # Dòng có thể là tên dự án (viết hoa đầu, không quá dài, không chứa từ khoá loại trừ)
        elif (
            3 < len(line) < 80
            and not any(k in line.lower() for k in ["experience","project","work"])
            and line[:1].isupper()
        ):
            names.append(line)
    # unique theo thứ tự
    seen, res = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            res.append(n)
    return res