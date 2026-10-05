import re
from typing import List, Dict, Set, Optional, Tuple


class SkillExtractor:
    """
    Extensible technical skill extraction and normalization engine.
    Uses pattern matching, alias mapping, and domain-categorized taxonomy.
    """

    # Primary Taxonomy categorized by technical domain
    TAXONOMY: Dict[str, List[str]] = {
        "Programming": [
            "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#",
            "Go", "Rust", "PHP", "Ruby", "Kotlin", "Swift", "Scala", "Dart",
            "R", "SQL", "Bash", "Shell", "PowerShell", "Perl", "Haskell", "Elixir"
        ],
        "Backend": [
            "FastAPI", "Django", "Flask", "Node.js", "Express", "Spring Boot",
            "REST API", "GraphQL", "ASP.NET", "NestJS", "Ruby on Rails",
            "Microservices", "gRPC", "Celery", "Kafka", "RabbitMQ", "WebSockets"
        ],
        "Frontend": [
            "React", "Angular", "Vue", "Next.js", "Nuxt.js", "Svelte",
            "HTML", "CSS", "Tailwind", "Bootstrap", "Redux", "Webpack",
            "Vite", "jQuery", "Sass", "Less", "TypeScript"
        ],
        "Database": [
            "PostgreSQL", "MySQL", "MongoDB", "SQLite", "Redis", "Cassandra",
            "Elasticsearch", "DynamoDB", "Oracle", "Firebase", "MSSQL",
            "MariaDB", "Supabase", "SQL", "Prisma", "SQLAlchemy"
        ],
        "AI/ML": [
            "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
            "TensorFlow", "PyTorch", "Scikit-learn", "Pandas", "NumPy",
            "OpenCV", "Keras", "HuggingFace", "LLM", "LangChain",
            "Data Analysis", "Data Science", "Statistics", "Transformers"
        ],
        "Cloud/DevOps": [
            "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Git", "GitHub",
            "GitLab", "CI/CD", "Linux", "Jenkins", "Terraform", "Ansible",
            "Nginx", "Serverless", "Prometheus", "Grafana", "Cloudflare"
        ],
    }

    # Alias / Abbreviation normalization mapping (lowercase key -> canonical name)
    ALIASES: Dict[str, str] = {
        "js": "JavaScript",
        "javascript": "JavaScript",
        "ts": "TypeScript",
        "typescript": "TypeScript",
        "py": "Python",
        "python": "Python",
        "golang": "Go",
        "go lang": "Go",
        "c++": "C++",
        "cpp": "C++",
        "c#": "C#",
        "csharp": "C#",
        "c sharp": "C#",
        "dotnet": "ASP.NET",
        ".net": "ASP.NET",
        "asp.net": "ASP.NET",
        "postgres": "PostgreSQL",
        "postgresql": "PostgreSQL",
        "pgsql": "PostgreSQL",
        "mongo": "MongoDB",
        "mongodb": "MongoDB",
        "react": "React",
        "reactjs": "React",
        "react.js": "React",
        "react native": "React",
        "node": "Node.js",
        "nodejs": "Node.js",
        "node.js": "Node.js",
        "vue": "Vue",
        "vuejs": "Vue",
        "vue.js": "Vue",
        "next": "Next.js",
        "nextjs": "Next.js",
        "next.js": "Next.js",
        "nuxt": "Nuxt.js",
        "nuxtjs": "Nuxt.js",
        "fastapi": "FastAPI",
        "fast api": "FastAPI",
        "django": "Django",
        "flask": "Flask",
        "spring": "Spring Boot",
        "springboot": "Spring Boot",
        "spring boot": "Spring Boot",
        "express": "Express",
        "expressjs": "Express",
        "express.js": "Express",
        "rest": "REST API",
        "rest api": "REST API",
        "restful": "REST API",
        "restful api": "REST API",
        "graphql": "GraphQL",
        "tailwind": "Tailwind",
        "tailwindcss": "Tailwind",
        "tailwind css": "Tailwind",
        "bootstrap": "Bootstrap",
        "html5": "HTML",
        "html": "HTML",
        "css3": "CSS",
        "css": "CSS",
        "sklearn": "Scikit-learn",
        "scikit learn": "Scikit-learn",
        "scikit-learn": "Scikit-learn",
        "numpy": "NumPy",
        "pandas": "Pandas",
        "tensorflow": "TensorFlow",
        "tf": "TensorFlow",
        "pytorch": "PyTorch",
        "opencv": "OpenCV",
        "ml": "Machine Learning",
        "machine learning": "Machine Learning",
        "dl": "Deep Learning",
        "deep learning": "Deep Learning",
        "nlp": "NLP",
        "natural language processing": "NLP",
        "computer vision": "Computer Vision",
        "cv": "Computer Vision",
        "llm": "LLM",
        "large language model": "LLM",
        "large language models": "LLM",
        "langchain": "LangChain",
        "k8s": "Kubernetes",
        "kubernetes": "Kubernetes",
        "docker": "Docker",
        "aws": "AWS",
        "amazon web services": "AWS",
        "gcp": "GCP",
        "google cloud": "GCP",
        "google cloud platform": "GCP",
        "azure": "Azure",
        "microsoft azure": "Azure",
        "git": "Git",
        "github": "GitHub",
        "gitlab": "GitLab",
        "ci/cd": "CI/CD",
        "cicd": "CI/CD",
        "continuous integration": "CI/CD",
        "linux": "Linux",
        "sql": "SQL",
        "mysql": "MySQL",
        "sqlite": "SQLite",
        "redis": "Redis",
        "sqlalchemy": "SQLAlchemy",
        "prisma": "Prisma",
    }

    def __init__(self):
        # Build canonical skill set
        self.canonical_skills: Set[str] = set()
        for cat_skills in self.TAXONOMY.values():
            self.canonical_skills.update(cat_skills)

        # Precompile regex search patterns for all canonical skills and aliases
        self._compiled_patterns: List[Tuple[re.Pattern, str]] = []
        self._build_compiled_patterns()

    def _build_compiled_patterns(self):
        """
        Build regex patterns with appropriate word boundary safety.
        Handles tricky tokens such as C++, C#, .NET, Go, R.
        """
        # Collect all phrases and their target canonical name
        phrase_map: Dict[str, str] = {}

        # 1. Canonical skills map to themselves
        for skill in self.canonical_skills:
            phrase_map[skill.lower()] = skill

        # 2. Aliases map to canonical names
        for alias, target in self.ALIASES.items():
            phrase_map[alias.lower()] = target

        # Sort phrases by length descending to match multi-word phrases first
        # e.g. "Machine Learning" before "Learning", "Spring Boot" before "Spring"
        sorted_phrases = sorted(phrase_map.keys(), key=lambda p: len(p), reverse=True)

        for phrase in sorted_phrases:
            target = phrase_map[phrase]

            # Special case for languages with symbols: C++, C#, .NET
            if phrase in ("c++", "cpp"):
                pattern = re.compile(r"(?:^|[\s,;/()\[\]{}])(c\+\+|cpp)(?:$|[\s,;/()\[\]{}])", re.IGNORECASE)
            elif phrase in ("c#", "csharp", "c sharp"):
                pattern = re.compile(r"(?:^|[\s,;/()\[\]{}])(c#|csharp|c\s+sharp)(?:$|[\s,;/()\[\]{}])", re.IGNORECASE)
            elif phrase in (".net", "dotnet"):
                pattern = re.compile(r"(?:^|[\s,;/()\[\]{}])(\.net|dotnet)(?:$|[\s,;/()\[\]{}])", re.IGNORECASE)
            elif phrase == "c":
                # Only match " C " in programming context to prevent matching single letter 'c'
                pattern = re.compile(r"(?:^|[\s,;/()\[\]{}])(c)(?:$|[\s,;/()\[\]{}])(?=\s*(?:programming|language|developer|,|\/))", re.IGNORECASE)
            elif phrase in ("go", "golang"):
                # Match "Golang" or "Go" with programming context or uppercase "Go" in skill lists
                pattern = re.compile(r"\b(golang)\b|(?:^|[\s,;/()\[\]{}])(Go)(?:$|[\s,;/()\[\]{}])(?=\s*(?:lang|developer|programming|,|\/))")
            elif phrase == "r":
                pattern = re.compile(r"(?:^|[\s,;/()\[\]{}])(r)(?:$|[\s,;/()\[\]{}])(?=\s*(?:programming|package|analytics|data|,|\/))", re.IGNORECASE)
            elif phrase == "js":
                pattern = re.compile(r"(?<!node\.)(?<!next\.)(?<!vue\.)(?<!nuxt\.)\bjs\b", re.IGNORECASE)
            elif phrase == "ts":
                pattern = re.compile(r"(?<!node\.)(?<!next\.)\bts\b", re.IGNORECASE)
            else:
                # Standard phrase with word boundaries
                escaped = re.escape(phrase)
                pattern = re.compile(rf"\b{escaped}\b", re.IGNORECASE)

            self._compiled_patterns.append((pattern, target))

    def normalize_skill(self, skill: str) -> Optional[str]:
        """
        Normalize a raw skill string to its canonical taxonomy name.
        """
        if not skill or not isinstance(skill, str):
            return None
        cleaned = skill.strip().lower()
        if cleaned in self.ALIASES:
            return self.ALIASES[cleaned]
        for canonical in self.canonical_skills:
            if cleaned == canonical.lower():
                return canonical
        # Fallback: capitalize if not in taxonomy
        return skill.strip().title()

    def extract_skills(self, text: Optional[str]) -> List[str]:
        """
        Extract and return a deduplicated, canonical list of technical skills found in text.
        """
        if not text or not isinstance(text, str):
            return []

        found: Set[str] = set()

        for pattern, canonical_name in self._compiled_patterns:
            if pattern.search(text):
                found.add(canonical_name)

        # Return sorted list for deterministic testing and consistent display
        return sorted(list(found))

    def normalize_skill_list(self, skills: Optional[List[str]]) -> List[str]:
        """
        Normalize and deduplicate an input list of skills.
        """
        if not skills:
            return []
        normalized_set: Set[str] = set()
        for s in skills:
            norm = self.normalize_skill(s)
            if norm:
                normalized_set.add(norm)
        return sorted(list(normalized_set))

    def categorize_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """
        Group a list of skills by their technical category.
        """
        result: Dict[str, List[str]] = {cat: [] for cat in self.TAXONOMY.keys()}
        result["Other"] = []

        for skill in skills:
            categorized = False
            for cat, cat_skills in self.TAXONOMY.items():
                if skill in cat_skills:
                    result[cat].append(skill)
                    categorized = True
                    break
            if not categorized:
                result["Other"].append(skill)

        # Remove empty categories
        return {k: v for k, v in result.items() if v}


skill_extractor = SkillExtractor()
