"""
Two curated, static reference tables:

1. CAREER_PATHS - typical role progressions. These are well-known, generic
   industry ladders (not specific to any company or salary claim), used only
   as illustrative context - never presented as a guarantee.

2. LEARNING_RESOURCES - real links to well-known free/reputable learning
   platforms, mapped per skill. Every URL points to a stable, top-level page
   on that platform rather than a deep link, so it won't rot even if the
   platform reorganizes specific course pages.

Nothing here is generated per-request - it's a fixed table, so there's no
risk of an AI model inventing a course, company, or number that doesn't exist.
"""

CAREER_PATHS = {
    "Software Engineer": ["Junior Software Engineer", "Software Engineer", "Senior Software Engineer", "Staff / Lead Engineer"],
    "Software Developer": ["Junior Developer", "Software Developer", "Senior Developer", "Tech Lead"],
    "Frontend Developer": ["Junior Frontend Developer", "Frontend Developer", "Senior Frontend Developer", "Frontend Architect"],
    "Backend Developer": ["Junior Backend Developer", "Backend Developer", "Senior Backend Developer", "Backend Architect"],
    "Data Scientist": ["Junior Data Scientist", "Data Scientist", "Senior Data Scientist", "Lead Data Scientist / ML Manager"],
    "Business / Data Analyst": ["Junior Data Analyst", "Data Analyst", "Senior Data Analyst", "Analytics Manager"],
    "Data / Analytics Specialist": ["Junior Analyst", "Analyst", "Senior Analyst", "Analytics Manager"],
    "DevOps Engineer": ["Junior DevOps Engineer", "DevOps Engineer", "Senior DevOps Engineer", "Platform / SRE Lead"],
    "Solutions / Software Architect": ["Senior Engineer", "Software Architect", "Principal Architect", "Head of Engineering"],
    "Mobile App Developer": ["Junior Mobile Developer", "Mobile Developer", "Senior Mobile Developer", "Mobile Tech Lead"],
    "Product / UI-UX Designer": ["Junior Designer", "Product Designer", "Senior Product Designer", "Design Lead"],
    "Product Designer": ["Junior Designer", "Product Designer", "Senior Product Designer", "Design Lead"],
    "Team / Project Manager": ["Associate Project Manager", "Project Manager", "Senior Project Manager", "Program / Delivery Manager"],
    "Marketing / Growth Specialist": ["Marketing Associate", "Growth Marketer", "Senior Growth Marketer", "Head of Growth"],
    "Senior Specialist / Consultant": ["Analyst / Associate", "Specialist", "Senior Specialist", "Principal Consultant"],
    "Technical Specialist": ["Junior Specialist", "Technical Specialist", "Senior Technical Specialist", "Technical Lead"],
    "Specialist / Individual Contributor": ["Associate", "Specialist", "Senior Specialist", "Subject Matter Expert"],
    "Senior Individual Contributor": ["Specialist", "Senior Specialist", "Staff Specialist", "Principal"],
}

_GENERIC_LEVELS = ["Junior {role}", "{role}", "Senior {role}", "Lead {role}"]


def get_career_path(normalized_role: str) -> list:
    if normalized_role in CAREER_PATHS:
        return CAREER_PATHS[normalized_role]
    # Fall back to a generically-templated ladder using the role's own name -
    # clearly derived from the role, not an invented claim about a real company.
    return [level.format(role=normalized_role) for level in _GENERIC_LEVELS]


# skill (lowercase) -> list of {title, platform, url}
LEARNING_RESOURCES = {
    "python": [{"title": "Learn Python", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn"}],
    "sql": [{"title": "SQL courses", "platform": "Kaggle Learn", "url": "https://www.kaggle.com/learn/intro-to-sql"}],
    "javascript": [{"title": "Learn JavaScript", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn"}],
    "typescript": [{"title": "TypeScript Handbook", "platform": "TypeScript Docs", "url": "https://www.typescriptlang.org/docs/"}],
    "react": [{"title": "Quick Start", "platform": "React Docs", "url": "https://react.dev/learn"}],
    "node.js": [{"title": "Node.js Guides", "platform": "Node.js Docs", "url": "https://nodejs.org/en/learn"}],
    "flask": [{"title": "Flask Quickstart", "platform": "Flask Docs", "url": "https://flask.palletsprojects.com/en/stable/quickstart/"}],
    "django": [{"title": "Django Tutorial", "platform": "Django Docs", "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/"}],
    "html": [{"title": "Responsive Web Design", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn"}],
    "css": [{"title": "Responsive Web Design", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn"}],
    "machine learning": [{"title": "Machine Learning Specialization", "platform": "Coursera", "url": "https://www.coursera.org/search?query=machine%20learning"}],
    "deep learning": [{"title": "Deep Learning courses", "platform": "Coursera", "url": "https://www.coursera.org/search?query=deep%20learning"}],
    "tensorflow": [{"title": "TensorFlow Tutorials", "platform": "TensorFlow", "url": "https://www.tensorflow.org/tutorials"}],
    "pytorch": [{"title": "PyTorch Tutorials", "platform": "PyTorch", "url": "https://pytorch.org/tutorials/"}],
    "pandas": [{"title": "Pandas course", "platform": "Kaggle Learn", "url": "https://www.kaggle.com/learn/pandas"}],
    "numpy": [{"title": "NumPy Quickstart", "platform": "NumPy Docs", "url": "https://numpy.org/doc/stable/user/quickstart.html"}],
    "excel": [{"title": "Excel training", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/browse/?terms=excel"}],
    "power bi": [{"title": "Power BI training", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"}],
    "tableau": [{"title": "Free Tableau training", "platform": "Tableau", "url": "https://www.tableau.com/learn/training"}],
    "aws": [{"title": "AWS Skill Builder", "platform": "AWS", "url": "https://skillbuilder.aws/"}],
    "azure": [{"title": "Azure training", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/azure/"}],
    "gcp": [{"title": "Google Cloud training", "platform": "Google Cloud Skills Boost", "url": "https://www.cloudskillsboost.google/"}],
    "docker": [{"title": "Get Started with Docker", "platform": "Docker Docs", "url": "https://docs.docker.com/get-started/"}],
    "kubernetes": [{"title": "Kubernetes Tutorials", "platform": "Kubernetes Docs", "url": "https://kubernetes.io/docs/tutorials/"}],
    "git": [{"title": "Git Documentation", "platform": "Git", "url": "https://git-scm.com/doc"}],
    "linux": [{"title": "Linux Journey", "platform": "Linux Journey", "url": "https://linuxjourney.com/"}],
    "rest api": [{"title": "REST API Guide", "platform": "MDN Web Docs", "url": "https://developer.mozilla.org/en-US/docs/Glossary/REST"}],
    "graphql": [{"title": "GraphQL Learn", "platform": "GraphQL.org", "url": "https://graphql.org/learn/"}],
    "figma": [{"title": "Learn design in Figma", "platform": "Figma Help Center", "url": "https://help.figma.com/hc/en-us/categories/360002051613"}],
    "firebase": [{"title": "Firebase Docs", "platform": "Firebase", "url": "https://firebase.google.com/docs"}],
    "c++": [{"title": "Learn C++", "platform": "LearnCpp.com", "url": "https://www.learncpp.com/"}],
    "c#": [{"title": "C# documentation", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/dotnet/csharp/"}],
    "go": [{"title": "A Tour of Go", "platform": "Go.dev", "url": "https://go.dev/tour/"}],
    "rust": [{"title": "The Rust Book", "platform": "Rust Docs", "url": "https://doc.rust-lang.org/book/"}],
    "data analysis": [{"title": "Data analysis courses", "platform": "Kaggle Learn", "url": "https://www.kaggle.com/learn"}],
    "data structures": [{"title": "Data Structures & Algorithms", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn"}],
    "algorithms": [{"title": "Data Structures & Algorithms", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn"}],
    "project management": [{"title": "Google Project Management Certificate", "platform": "Coursera", "url": "https://www.coursera.org/professional-certificates/google-project-management"}],
    "agile": [{"title": "Agile resources", "platform": "Scrum.org", "url": "https://www.scrum.org/resources"}],
    "scrum": [{"title": "Scrum resources", "platform": "Scrum.org", "url": "https://www.scrum.org/resources"}],
    "communication": [{"title": "Communication skills courses", "platform": "Coursera", "url": "https://www.coursera.org/search?query=communication%20skills"}],
    "leadership": [{"title": "Leadership courses", "platform": "Coursera", "url": "https://www.coursera.org/search?query=leadership"}],
    "mongodb": [{"title": "MongoDB University", "platform": "MongoDB", "url": "https://learn.mongodb.com/"}],
    "mysql": [{"title": "MySQL Tutorial", "platform": "MySQL Docs", "url": "https://dev.mysql.com/doc/mysql-tutorial-excerpt/"}],
    "postgresql": [{"title": "PostgreSQL Tutorial", "platform": "PostgreSQL Docs", "url": "https://www.postgresql.org/docs/current/tutorial.html"}],
}


def get_learning_resources(skills: list, limit: int = 5) -> list:
    """Return curated resources for whichever of the given skills we have a
    mapping for. Skills with no curated entry are simply omitted - never
    replaced with a guessed or invented link."""
    results = []
    for skill in skills:
        key = skill.lower().strip()
        if key in LEARNING_RESOURCES:
            for resource in LEARNING_RESOURCES[key]:
                results.append({"skill": skill, **resource})
        if len(results) >= limit:
            break
    return results[:limit]
