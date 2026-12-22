"""Career catalog and transparent rule-based matching engine.

This module defines the career profiles, curated learning roadmaps, open
resources, and the rule-based overlap scoring baseline. Matching scores are
exploratory guidance signals rather than predictions of employment outcomes.
"""

from __future__ import annotations

CATEGORIES = [
    "All",
    "Software & Apps",
    "Data & AI",
    "Security & Cloud",
    "Design & Quality",
]

EDUCATION_LEVELS = [
    "School student",
    "Diploma",
    "Undergraduate",
    "Postgraduate",
    "Self-taught / Career switcher",
]

WORK_STYLES = [
    {"id": "analytical", "label": "Analytical & research-driven"},
    {"id": "builder", "label": "Hands-on product building"},
    {"id": "creative", "label": "Visual & user-focused"},
    {"id": "systems", "label": "Systems, reliability & defense"},
]

ALL_INTERESTS = [
    "Technology",
    "Problem Solving",
    "Building Apps",
    "Data",
    "Mathematics",
    "Research",
    "Design",
    "User Experience",
    "Security",
    "Automation",
    "Cloud Infrastructure",
    "Mobile",
]

ALL_SKILLS = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "HTML",
    "CSS",
    "PHP",
    "SQL",
    "Mathematics",
    "Statistics",
    "Networking",
    "Linux",
    "Cloud Basics",
    "Git",
    "Problem Solving",
    "UI Prototyping",
    "Testing",
]

CAREERS: dict[str, dict] = {
    "Software Developer": {
        "slug": "software-developer",
        "category": "Software & Apps",
        "tagline": "Design, write, and maintain reliable software applications.",
        "summary": (
            "Software developers turn requirements into working tools, services, "
            "and desktop or backend applications. The role balances structured "
            "problem solving, clean architecture, testing, and team collaboration."
        ),
        "interests": ["Technology", "Problem Solving", "Building Apps", "Automation"],
        "skills": ["Python", "Java", "JavaScript", "Git", "Problem Solving"],
        "work_styles": ["builder", "analytical"],
        "entry_roles": [
            "Junior Software Engineer",
            "Backend Developer Trainee",
            "Application Developer",
        ],
        "responsibilities": [
            "Break complex requirements into clean, maintainable modules and APIs",
            "Write unit tests, debug defects, and review teammates' code",
            "Use version control (Git) and collaborate through iterative releases",
            "Document technical decisions and improve performance over time",
        ],
        "roadmap": [
            "Learn programming fundamentals in Python or Java",
            "Master Git, debugging, and writing clean modular code",
            "Practice data structures, algorithms, and problem solving",
            "Build and test two complete applications with a REST API",
            "Publish a documented portfolio on GitHub and prepare for interviews",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Foundations",
                "duration": "Weeks 1–4",
                "tasks": [
                    "Variables, control flow, functions, and OOP in Python or Java",
                    "Basic command-line fluency and Git branching workflow",
                ],
            },
            {
                "phase": "Phase 2 · Core Engineering",
                "duration": "Weeks 5–10",
                "tasks": [
                    "Core data structures: arrays, hash maps, trees, and complexity",
                    "Unit testing, error handling, and reading official documentation",
                ],
            },
            {
                "phase": "Phase 3 · Applied Projects",
                "duration": "Weeks 11–16",
                "tasks": [
                    "Build a CLI utility and a database-backed web API",
                    "Containerize or deploy one project so others can try it live",
                ],
            },
            {
                "phase": "Phase 4 · Portfolio & Readiness",
                "duration": "Weeks 17–20",
                "tasks": [
                    "Write clear READMEs with architecture diagrams and setup steps",
                    "Practice explaining trade-offs during mock coding interviews",
                ],
            },
        ],
        "resources": [
            {"title": "Python Official Tutorial", "url": "https://docs.python.org/3/tutorial/", "type": "Docs"},
            {"title": "Pro Git Book", "url": "https://git-scm.com/book/en/v2", "type": "Guide"},
            {"title": "Software Engineering Roadmap", "url": "https://roadmap.sh/computer-science", "type": "Roadmap"},
        ],
    },
    "Web Developer": {
        "slug": "web-developer",
        "category": "Software & Apps",
        "tagline": "Craft fast, accessible websites and interactive web apps.",
        "summary": (
            "Web developers build the interfaces and server-side logic that power "
            "modern websites. It suits learners who enjoy quick visual feedback, "
            "responsive layouts, accessibility, and shipping user-facing features."
        ),
        "interests": ["Building Apps", "Design", "Technology", "User Experience"],
        "skills": ["HTML", "CSS", "JavaScript", "PHP", "Git"],
        "work_styles": ["builder", "creative"],
        "entry_roles": [
            "Junior Frontend Developer",
            "Full-Stack Web Intern",
            "Web Designer & Developer",
        ],
        "responsibilities": [
            "Translate design mockups into semantic, accessible HTML and CSS",
            "Build responsive, interactive experiences with modern JavaScript",
            "Connect frontend views to backend routes, APIs, and databases",
            "Audit page speed, cross-browser compatibility, and SEO basics",
        ],
        "roadmap": [
            "Master semantic HTML, Flexbox, Grid, and responsive CSS",
            "Practice modern JavaScript, DOM events, and fetch API calls",
            "Build responsive multi-page websites with accessible markup",
            "Learn a backend stack (Flask, Node.js, or PHP) and SQL basics",
            "Create and deploy a full-stack web project with authentication",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Web Foundations",
                "duration": "Weeks 1–4",
                "tasks": [
                    "Semantic HTML5, forms, accessibility landmarks, and SEO meta tags",
                    "CSS layout systems: Flexbox, Grid, custom properties, and media queries",
                ],
            },
            {
                "phase": "Phase 2 · Interactivity",
                "duration": "Weeks 5–9",
                "tasks": [
                    "JavaScript fundamentals, async/await, and DOM manipulation",
                    "Consuming REST APIs and handling loading or error states cleanly",
                ],
            },
            {
                "phase": "Phase 3 · Full-Stack Basics",
                "duration": "Weeks 10–15",
                "tasks": [
                    "Server routing, templates, form validation, and relational data",
                    "Compare Flask/Python, PHP, or Node.js on one CRUD application",
                ],
            },
            {
                "phase": "Phase 4 · Launch & Polish",
                "duration": "Weeks 16–18",
                "tasks": [
                    "Measure Core Web Vitals and verify mobile responsiveness",
                    "Deploy a personal portfolio featuring 2–3 live case studies",
                ],
            },
        ],
        "resources": [
            {"title": "MDN Web Docs", "url": "https://developer.mozilla.org/", "type": "Docs"},
            {"title": "freeCodeCamp Responsive Web Design", "url": "https://www.freecodecamp.org/learn/", "type": "Course"},
            {"title": "Web Developer Roadmap", "url": "https://roadmap.sh/frontend", "type": "Roadmap"},
        ],
    },
    "Data Analyst": {
        "slug": "data-analyst",
        "category": "Data & AI",
        "tagline": "Turn raw datasets into clear answers and visual stories.",
        "summary": (
            "Data analysts collect, clean, query, and visualize data so teams can "
            "make evidence-based decisions. The role blends curiosity, structured "
            "SQL queries, statistical thinking, and clear written storytelling."
        ),
        "interests": ["Data", "Mathematics", "Research", "Problem Solving"],
        "skills": ["Python", "SQL", "Statistics", "Mathematics", "Problem Solving"],
        "work_styles": ["analytical"],
        "entry_roles": [
            "Junior Data Analyst",
            "Business Intelligence Analyst",
            "Reporting Associate",
        ],
        "responsibilities": [
            "Query and join operational tables using SQL to answer team questions",
            "Clean missing values, duplicates, and inconsistent formatting",
            "Build clear charts, pivot tables, and interactive dashboards",
            "Communicate findings, assumptions, and limitations to non-technical peers",
        ],
        "roadmap": [
            "Learn spreadsheets (formulas, pivots, and clean summary charts)",
            "Practice SQL joins, aggregations, CTEs, and window functions",
            "Analyze real datasets with Python (pandas and visualization libraries)",
            "Review descriptive statistics, distributions, and basic hypothesis testing",
            "Build and present an end-to-end public data dashboard",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Spreadsheets & SQL",
                "duration": "Weeks 1–4",
                "tasks": [
                    "Pivot tables, lookups, and KPI definitions in spreadsheets",
                    "SELECT, GROUP BY, JOIN, subqueries, and CTEs in SQL",
                ],
            },
            {
                "phase": "Phase 2 · Python & Statistics",
                "duration": "Weeks 5–10",
                "tasks": [
                    "Data cleaning and exploratory analysis using pandas",
                    "Mean/median, variance, correlation, and avoiding biased conclusions",
                ],
            },
            {
                "phase": "Phase 3 · Visualization",
                "duration": "Weeks 11–14",
                "tasks": [
                    "Choose effective chart types and write concise executive summaries",
                    "Build an interactive dashboard using public civic or open datasets",
                ],
            },
            {
                "phase": "Phase 4 · Storytelling Portfolio",
                "duration": "Weeks 15–16",
                "tasks": [
                    "Document data sources, caveats, and reproducible notebooks",
                    "Practice answering open-ended case study questions aloud",
                ],
            },
        ],
        "resources": [
            {"title": "SQLBolt Interactive Lessons", "url": "https://sqlbolt.com/", "type": "Course"},
            {"title": "pandas Getting Started", "url": "https://pandas.pydata.org/docs/getting_started/index.html", "type": "Docs"},
            {"title": "Data Analyst Roadmap", "url": "https://roadmap.sh/data-analyst", "type": "Roadmap"},
        ],
    },
    "AI / Machine Learning Engineer": {
        "slug": "ai-ml-engineer",
        "category": "Data & AI",
        "tagline": "Build, evaluate, and ship data-driven intelligent models.",
        "summary": (
            "AI and machine learning engineers design predictive models, NLP tools, "
            "and evaluation pipelines. The work requires solid math intuition, clean "
            "Python engineering, rigorous validation, and awareness of model limits."
        ),
        "interests": ["Technology", "Data", "Research", "Mathematics", "Problem Solving"],
        "skills": ["Python", "Mathematics", "Statistics", "SQL", "Problem Solving"],
        "work_styles": ["analytical", "builder"],
        "entry_roles": [
            "Junior ML Engineer",
            "Applied AI Intern",
            "Data Science Associate",
        ],
        "responsibilities": [
            "Prepare labeled datasets, engineer features, and prevent data leakage",
            "Train baseline and candidate models, measuring precision/recall or error",
            "Perform error analysis to catch bias, edge cases, and overfitting",
            "Package reproducible models behind clean APIs and monitor drift",
        ],
        "roadmap": [
            "Strengthen Python, linear algebra, probability, and statistics",
            "Learn data wrangling and exploratory visualization",
            "Train and evaluate supervised and unsupervised models in scikit-learn",
            "Explore neural networks, NLP, and responsible AI evaluation practices",
            "Publish an end-to-end AI project with transparent error analysis",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Math & Python Core",
                "duration": "Weeks 1–5",
                "tasks": [
                    "NumPy vectorization, pandas, and reproducible virtual environments",
                    "Linear algebra basics, derivatives, probability, and Bayes' rule",
                ],
            },
            {
                "phase": "Phase 2 · Classical ML",
                "duration": "Weeks 6–11",
                "tasks": [
                    "Train/validation/test splits, cross-validation, and overfitting",
                    "Decision trees, linear/logistic models, ensembles, and clustering",
                ],
            },
            {
                "phase": "Phase 3 · Deep Learning & NLP",
                "duration": "Weeks 12–17",
                "tasks": [
                    "Build a small neural network and experiment with text features",
                    "Evaluate fairness, calibration, and failure modes honestly",
                ],
            },
            {
                "phase": "Phase 4 · Deployment",
                "duration": "Weeks 18–22",
                "tasks": [
                    "Serve a trained model through a Flask or FastAPI endpoint",
                    "Write a model card describing dataset limits and intended use",
                ],
            },
        ],
        "resources": [
            {"title": "scikit-learn User Guide", "url": "https://scikit-learn.org/stable/user_guide.html", "type": "Docs"},
            {"title": "Google Machine Learning Crash Course", "url": "https://developers.google.com/machine-learning/crash-course", "type": "Course"},
            {"title": "AI & Data Scientist Roadmap", "url": "https://roadmap.sh/ai-data-scientist", "type": "Roadmap"},
        ],
    },
    "Cybersecurity Analyst": {
        "slug": "cybersecurity-analyst",
        "category": "Security & Cloud",
        "tagline": "Protect systems, networks, and users from digital threats.",
        "summary": (
            "Cybersecurity analysts monitor logs, harden configurations, assess "
            "vulnerabilities, and respond to security incidents. It rewards careful "
            "investigation, strong networking fundamentals, and ethical discipline."
        ),
        "interests": ["Technology", "Problem Solving", "Research", "Security"],
        "skills": ["Networking", "Linux", "Python", "Problem Solving"],
        "work_styles": ["systems", "analytical"],
        "entry_roles": [
            "SOC Analyst (Tier 1)",
            "Junior Security Analyst",
            "Vulnerability Assessment Intern",
        ],
        "responsibilities": [
            "Monitor alerts, inspect network traffic, and triage suspicious events",
            "Harden operating systems, web services, and access permissions",
            "Document incidents, root causes, and clear remediation checklists",
            "Educate developers and users on phishing and safe security practices",
        ],
        "roadmap": [
            "Learn computer networking (TCP/IP, DNS, HTTP, firewalls)",
            "Build comfort on the Linux command line and system logs",
            "Study core security principles, authentication, and OWASP Top 10",
            "Practice defensive and ethical exercises inside legal sandbox labs",
            "Automate log parsing with Python and build a documented lab portfolio",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Networking & OS",
                "duration": "Weeks 1–5",
                "tasks": [
                    "IP addressing, routing, DNS, TLS, and HTTP request anatomy",
                    "Linux file permissions, processes, SSH, and systemd logs",
                ],
            },
            {
                "phase": "Phase 2 · Security Fundamentals",
                "duration": "Weeks 6–10",
                "tasks": [
                    "CIA triad, least privilege, hashing vs encryption, and MFA",
                    "Common web vulnerabilities from the OWASP Top 10 list",
                ],
            },
            {
                "phase": "Phase 3 · Hands-On Labs",
                "duration": "Weeks 11–16",
                "tasks": [
                    "Analyze packet captures and simulated incident timelines",
                    "Write small Python scripts to parse logs and flag anomalies",
                ],
            },
            {
                "phase": "Phase 4 · Portfolio & Ethics",
                "duration": "Weeks 17–20",
                "tasks": [
                    "Publish write-ups of legal CTF or home-lab hardening projects",
                    "Review entry-level frameworks and responsible disclosure norms",
                ],
            },
        ],
        "resources": [
            {"title": "OWASP Top Ten", "url": "https://owasp.org/www-project-top-ten/", "type": "Guide"},
            {"title": "Cisco Networking Basics", "url": "https://www.netacad.com/", "type": "Course"},
            {"title": "Cyber Security Roadmap", "url": "https://roadmap.sh/cyber-security", "type": "Roadmap"},
        ],
    },
    "UI/UX Designer": {
        "slug": "ui-ux-designer",
        "category": "Design & Quality",
        "tagline": "Shape intuitive, accessible, and human-centered interfaces.",
        "summary": (
            "UI/UX designers research how people actually use digital products, "
            "map user flows, prototype layouts, and test clarity before engineering "
            "begins. It blends empathy, visual craft, typography, and structured feedback."
        ),
        "interests": ["Design", "User Experience", "Research", "Building Apps"],
        "skills": ["UI Prototyping", "HTML", "CSS", "Problem Solving"],
        "work_styles": ["creative", "analytical"],
        "entry_roles": [
            "Junior Product Designer",
            "UX Research Assistant",
            "UI Design Intern",
        ],
        "responsibilities": [
            "Run user interviews, map journeys, and clarify real pain points",
            "Sketch wireframes and build interactive clickable prototypes",
            "Design accessible color palettes, typography scales, and components",
            "Test prototypes with users and refine flows based on observations",
        ],
        "roadmap": [
            "Learn visual hierarchy, typography, spacing, and color contrast",
            "Practice user research methods, personas, and task-flow mapping",
            "Build reusable component libraries and interactive prototypes",
            "Learn enough HTML/CSS to collaborate smoothly with developers",
            "Publish 3 detailed UX case studies showing problem, process, and outcome",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Visual Principles",
                "duration": "Weeks 1–4",
                "tasks": [
                    "Grid alignment, typographic scale, contrast ratios, and whitespace",
                    "Critique real apps to understand why flows feel clear or cluttered",
                ],
            },
            {
                "phase": "Phase 2 · UX Research",
                "duration": "Weeks 5–8",
                "tasks": [
                    "User interviews, journey maps, and concise problem statements",
                    "Low-fidelity wireframes and rapid usability testing with 3–5 peers",
                ],
            },
            {
                "phase": "Phase 3 · Prototyping",
                "duration": "Weeks 9–13",
                "tasks": [
                    "Design tokens, states (hover, empty, error), and responsive frames",
                    "Translate a key prototype screen into clean HTML/CSS",
                ],
            },
            {
                "phase": "Phase 4 · Case Studies",
                "duration": "Weeks 14–16",
                "tasks": [
                    "Document trade-offs and before/after iterations, not just final pixels",
                    "Build a clean, accessible portfolio site showcasing 3 projects",
                ],
            },
        ],
        "resources": [
            {"title": "W3C Web Accessibility Intro", "url": "https://www.w3.org/WAI/fundamentals/", "type": "Guide"},
            {"title": "Nielsen Norman Group Articles", "url": "https://www.nngroup.com/articles/", "type": "Guide"},
            {"title": "UX Design Roadmap", "url": "https://roadmap.sh/ux-design", "type": "Roadmap"},
        ],
    },
    "Cloud & DevOps Engineer": {
        "slug": "cloud-devops-engineer",
        "category": "Security & Cloud",
        "tagline": "Automate deployments, keep systems healthy, and scale infrastructure.",
        "summary": (
            "Cloud and DevOps engineers bridge software development and operations. "
            "They build repeatable CI/CD pipelines, manage Linux servers and containers, "
            "monitor uptime, and help engineering teams ship safely."
        ),
        "interests": ["Cloud Infrastructure", "Automation", "Technology", "Security"],
        "skills": ["Linux", "Cloud Basics", "Networking", "Python", "Git"],
        "work_styles": ["systems", "builder"],
        "entry_roles": [
            "Junior DevOps Engineer",
            "Cloud Support Associate",
            "Site Reliability Intern",
        ],
        "responsibilities": [
            "Automate build, test, and deployment pipelines using CI/CD workflows",
            "Package applications in containers and configure cloud environments",
            "Set up logging, metrics, backups, and clear uptime alerts",
            "Reduce manual operational chores through scripting and docs",
        ],
        "roadmap": [
            "Get comfortable with Linux shells, processes, SSH, and networking",
            "Master Git workflows and automated testing in CI pipelines",
            "Containerize a web app with Docker and manage environment variables",
            "Learn core cloud concepts (compute, storage, IAM, and cost hygiene)",
            "Deploy a monitored, reproducible project with automated rollbacks",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Linux & Scripting",
                "duration": "Weeks 1–4",
                "tasks": [
                    "Shell commands, permissions, cron jobs, and basic Bash/Python scripts",
                    "DNS, TLS certificates, reverse proxies, and HTTP status codes",
                ],
            },
            {
                "phase": "Phase 2 · Containers & CI",
                "duration": "Weeks 5–10",
                "tasks": [
                    "Write clean Dockerfiles and local multi-service Compose files",
                    "Configure GitHub Actions to lint, test, and build on every push",
                ],
            },
            {
                "phase": "Phase 3 · Cloud Fundamentals",
                "duration": "Weeks 11–16",
                "tasks": [
                    "Least-privilege IAM, managed databases, object storage, and budgets",
                    "Write infrastructure configs declaratively with reproducible steps",
                ],
            },
            {
                "phase": "Phase 4 · Observability",
                "duration": "Weeks 17–20",
                "tasks": [
                    "Add health checks, structured logs, and latency/error dashboards",
                    "Document a simple incident runbook and post-mortem template",
                ],
            },
        ],
        "resources": [
            {"title": "Docker Get Started", "url": "https://docs.docker.com/get-started/", "type": "Docs"},
            {"title": "GitHub Actions Docs", "url": "https://docs.github.com/en/actions", "type": "Docs"},
            {"title": "DevOps Roadmap", "url": "https://roadmap.sh/devops", "type": "Roadmap"},
        ],
    },
    "Mobile App Developer": {
        "slug": "mobile-app-developer",
        "category": "Software & Apps",
        "tagline": "Build responsive Android, iOS, and cross-platform mobile apps.",
        "summary": (
            "Mobile developers design and ship software built for small screens, "
            "touch gestures, offline reliability, and battery efficiency. The path "
            "pairs strong programming habits with sharp attention to usability."
        ),
        "interests": ["Mobile", "Building Apps", "Design", "User Experience", "Technology"],
        "skills": ["Java", "JavaScript", "TypeScript", "Git", "UI Prototyping"],
        "work_styles": ["builder", "creative"],
        "entry_roles": [
            "Junior Android Developer",
            "Cross-Platform Mobile Intern",
            "Junior App Engineer",
        ],
        "responsibilities": [
            "Implement smooth navigation, forms, and adaptive layouts for phones",
            "Integrate device features, local storage, and REST API sync",
            "Handle offline states, permissions, and accessibility font scaling",
            "Profile startup time, memory usage, and release builds for stores",
        ],
        "roadmap": [
            "Choose a starting track: Kotlin/Android, Swift/iOS, or cross-platform",
            "Learn layout systems, navigation stacks, and clean state management",
            "Connect apps to APIs with proper caching and offline fallbacks",
            "Add unit/UI tests and test across multiple screen sizes",
            "Publish a polished utility or campus app with clear user feedback",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Language & UI",
                "duration": "Weeks 1–5",
                "tasks": [
                    "Solid OOP/async basics in Java/Kotlin or TypeScript/Dart",
                    "Build 3 clean static screens with adaptive phone layouts",
                ],
            },
            {
                "phase": "Phase 2 · State & Data",
                "duration": "Weeks 6–10",
                "tasks": [
                    "Navigation patterns, forms, validation, and local persistence",
                    "Fetch API data with loading, retry, and empty-state feedback",
                ],
            },
            {
                "phase": "Phase 3 · Quality & Polish",
                "duration": "Weeks 11–15",
                "tasks": [
                    "Touch target sizing, dark/light contrast, and screen reader labels",
                    "Automated UI smoke tests and crash-free error handling",
                ],
            },
            {
                "phase": "Phase 4 · Release Portfolio",
                "duration": "Weeks 16–18",
                "tasks": [
                    "Record a short walkthrough demo and publish clean source code",
                    "Collect feedback from 5 real users and ship a v1.1 update",
                ],
            },
        ],
        "resources": [
            {"title": "Android Developers Training", "url": "https://developer.android.com/courses", "type": "Course"},
            {"title": "MDN Mobile Web Guides", "url": "https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps", "type": "Docs"},
            {"title": "Android Developer Roadmap", "url": "https://roadmap.sh/android", "type": "Roadmap"},
        ],
    },
    "Database Administrator": {
        "slug": "database-administrator",
        "category": "Data & AI",
        "tagline": "Keep organizational data accurate, fast, secure, and recoverable.",
        "summary": (
            "Database administrators model schemas, tune slow queries, automate "
            "backups, and protect sensitive records. It is an ideal fit for methodical "
            "thinkers who enjoy precision, reliability, and backend foundations."
        ),
        "interests": ["Data", "Technology", "Security", "Problem Solving"],
        "skills": ["SQL", "Linux", "Networking", "Python", "Problem Solving"],
        "work_styles": ["systems", "analytical"],
        "entry_roles": [
            "Junior Database Administrator",
            "SQL Developer Trainee",
            "Data Operations Analyst",
        ],
        "responsibilities": [
            "Design normalized relational schemas with clear keys and constraints",
            "Analyze execution plans and create targeted indexes to speed queries",
            "Automate backup schedules and regularly rehearse full recovery",
            "Manage role-based access control, auditing, and schema migrations",
        ],
        "roadmap": [
            "Master relational modeling, normalization, and ACID transactions",
            "Practice advanced SQL queries, constraints, views, and indexing",
            "Administer PostgreSQL or MySQL on Linux with user roles and permissions",
            "Automate backup verification, health monitoring, and migrations",
            "Document a benchmarked schema and recovery lab project",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Relational Theory",
                "duration": "Weeks 1–4",
                "tasks": [
                    "Primary/foreign keys, normalization (1NF–3NF), and ER diagrams",
                    "Transactions, isolation levels, and referential integrity",
                ],
            },
            {
                "phase": "Phase 2 · Query Tuning",
                "duration": "Weeks 5–9",
                "tasks": [
                    "EXPLAIN plans, B-tree indexes, and spotting full-table scans",
                    "Writing readable CTEs, aggregations, and safe bulk updates",
                ],
            },
            {
                "phase": "Phase 3 · Operations",
                "duration": "Weeks 10–14",
                "tasks": [
                    "Role-based grants, TLS connections, and connection pooling",
                    "Automated backups and actually restoring into a fresh test instance",
                ],
            },
            {
                "phase": "Phase 4 · Capstone Lab",
                "duration": "Weeks 15–16",
                "tasks": [
                    "Model a realistic app database with synthetic data and benchmarks",
                    "Write a clear migration and disaster-recovery checklist",
                ],
            },
        ],
        "resources": [
            {"title": "PostgreSQL Official Tutorial", "url": "https://www.postgresql.org/docs/current/tutorial.html", "type": "Docs"},
            {"title": "Use The Index, Luke", "url": "https://use-the-index-luke.com/", "type": "Guide"},
            {"title": "PostgreSQL DBA Roadmap", "url": "https://roadmap.sh/postgresql-dba", "type": "Roadmap"},
        ],
    },
    "QA & Automation Engineer": {
        "slug": "qa-automation-engineer",
        "category": "Design & Quality",
        "tagline": "Champion software quality through thoughtful testing and automation.",
        "summary": (
            "QA and automation engineers uncover edge cases before users do. They "
            "design test plans, reproduce tricky bugs clearly, and write automated "
            "suites that give engineering teams confidence on every release."
        ),
        "interests": ["Automation", "Problem Solving", "Technology", "User Experience"],
        "skills": ["Testing", "Python", "JavaScript", "SQL", "Git"],
        "work_styles": ["systems", "analytical"],
        "entry_roles": [
            "Junior QA Engineer",
            "Test Automation Trainee",
            "Software Quality Analyst",
        ],
        "responsibilities": [
            "Design test cases covering happy paths, edge cases, and accessibility",
            "Automate regression and API tests inside CI pipelines",
            "Write crisp, reproducible bug reports with logs and expected results",
            "Verify database state, performance regressions, and mobile layouts",
        ],
        "roadmap": [
            "Learn manual testing concepts, boundary analysis, and bug reporting",
            "Practice API testing and asserting responses with SQL checks",
            "Write automated unit, integration, and end-to-end browser tests",
            "Integrate automated suites into GitHub Actions CI workflows",
            "Build a sample test automation repository covering a live demo app",
        ],
        "roadmap_phases": [
            {
                "phase": "Phase 1 · Testing Mindset",
                "duration": "Weeks 1–3",
                "tasks": [
                    "Test pyramid, risk-based testing, and clear reproduction steps",
                    "Write test plans for forms, authentication, and error recovery",
                ],
            },
            {
                "phase": "Phase 2 · API & Data Checks",
                "duration": "Weeks 4–7",
                "tasks": [
                    "HTTP status codes, JSON schema checks, and SQL verification",
                    "Automated API test suites in Python (pytest / unittest)",
                ],
            },
            {
                "phase": "Phase 3 · Browser Automation",
                "duration": "Weeks 8–12",
                "tasks": [
                    "Stable selectors, waits, and end-to-end tests with Playwright",
                    "Cross-viewport checks and basic keyboard accessibility audits",
                ],
            },
            {
                "phase": "Phase 4 · Continuous Quality",
                "duration": "Weeks 13–15",
                "tasks": [
                    "Run regression suites automatically on pull requests via CI",
                    "Publish test coverage reports and flake-investigation notes",
                ],
            },
        ],
        "resources": [
            {"title": "pytest Documentation", "url": "https://docs.pytest.org/", "type": "Docs"},
            {"title": "Playwright Docs", "url": "https://playwright.dev/docs/intro", "type": "Docs"},
            {"title": "QA Engineer Roadmap", "url": "https://roadmap.sh/qa", "type": "Roadmap"},
        ],
    },
}

SAMPLE_PROFILES = [
    {
        "id": "data-curious",
        "label": "Data curious",
        "name": "Aarav",
        "education": "Undergraduate",
        "work_style": "analytical",
        "interests": ["Data", "Mathematics", "Research"],
        "skills": ["Python", "SQL", "Statistics"],
    },
    {
        "id": "web-builder",
        "label": "Web builder",
        "name": "Meera",
        "education": "School student",
        "work_style": "creative",
        "interests": ["Building Apps", "Design", "User Experience"],
        "skills": ["HTML", "CSS", "JavaScript"],
    },
    {
        "id": "security-minded",
        "label": "Security minded",
        "name": "Rohan",
        "education": "Diploma",
        "work_style": "systems",
        "interests": ["Security", "Technology", "Problem Solving"],
        "skills": ["Networking", "Linux", "Python"],
    },
]


def get_career_by_slug(slug: str) -> tuple[str, dict] | tuple[None, None]:
    """Return (career_title, career_profile) matching a URL slug."""
    for title, profile in CAREERS.items():
        if profile["slug"] == slug:
            return title, profile
    return None, None


def list_careers(category: str | None = None, query: str | None = None) -> list[dict]:
    """Return career summaries filtered by optional category and search query."""
    norm_cat = (category or "").strip()
    norm_q = (query or "").strip().lower()
    items = []

    for title, profile in CAREERS.items():
        if norm_cat and norm_cat != "All" and profile["category"] != norm_cat:
            continue
        if norm_q:
            haystack = " ".join(
                [
                    title,
                    profile["category"],
                    profile["tagline"],
                    profile["summary"],
                    " ".join(profile["interests"]),
                    " ".join(profile["skills"]),
                ]
            ).lower()
            if norm_q not in haystack:
                continue
        items.append({"title": title, **profile})

    return items


def score_career_baseline(
    career_title: str,
    profile: dict,
    selected_interests: set[str],
    selected_skills: set[str],
    work_style: str | None = None,
) -> dict:
    """Compute a transparent overlap breakdown for a single career."""
    profile_interests = set(profile["interests"])
    profile_skills = set(profile["skills"])

    interest_matches = sorted(selected_interests.intersection(profile_interests))
    skill_matches = sorted(selected_skills.intersection(profile_skills))
    missing_skills = sorted(profile_skills - selected_skills)
    missing_interests = sorted(profile_interests - selected_interests)

    total_possible = len(profile_interests) + len(profile_skills)
    matched_count = len(interest_matches) + len(skill_matches)

    base_score = round(100 * matched_count / total_possible) if total_possible else 0
    interest_score = (
        round(100 * len(interest_matches) / len(profile_interests))
        if profile_interests
        else 0
    )
    skill_score = (
        round(100 * len(skill_matches) / len(profile_skills))
        if profile_skills
        else 0
    )

    work_style_match = bool(work_style and work_style in profile.get("work_styles", []))
    style_bonus = 6 if work_style_match else 0
    adjusted_score = min(100, base_score + style_bonus) if matched_count > 0 else 0

    return {
        "title": career_title,
        "slug": profile["slug"],
        "category": profile["category"],
        "tagline": profile["tagline"],
        "summary": profile["summary"],
        "score": adjusted_score,
        "baseline_score": adjusted_score,
        "raw_overlap_score": base_score,
        "interest_score": interest_score,
        "skill_score": skill_score,
        "work_style_match": work_style_match,
        "matched_interests": interest_matches,
        "missing_interests": missing_interests,
        "matched_skills": skill_matches,
        "missing_skills": missing_skills,
        "roadmap": profile["roadmap"],
        "roadmap_phases": profile["roadmap_phases"],
        "entry_roles": profile["entry_roles"],
        "resources": profile["resources"],
    }


def rank_all_careers(
    interests: list[str],
    skills: list[str],
    work_style: str | None = None,
) -> list[dict]:
    """Rank every career in the catalog using the transparent rule-based baseline."""
    selected_interests = set(interests)
    selected_skills = set(skills)
    scored = [
        score_career_baseline(title, profile, selected_interests, selected_skills, work_style)
        for title, profile in CAREERS.items()
    ]
    return sorted(
        scored,
        key=lambda item: (item["score"], item["skill_score"], len(item["matched_interests"])),
        reverse=True,
    )


def recommend_careers(
    interests: list[str],
    skills: list[str],
    work_style: str | None = None,
    top_k: int = 3,
) -> list[dict]:
    """Return top career recommendations using the baseline overlap engine."""
    return rank_all_careers(interests, skills, work_style=work_style)[:top_k]
