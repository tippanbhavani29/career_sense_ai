from typing import List, Dict

QUESTION_BANK: Dict[str, List[Dict]] = {
    "AI/ML": [
        {"id": 1, "question_text": "What does 'overfitting' mean in machine learning?", "options": ["Model performs well on training data but poorly on test data", "Model performs poorly on all data", "Model is too simple", "Model has too few parameters"], "correct_answer": "Model performs well on training data but poorly on test data", "difficulty": "easy", "points": 10, "skill": "ML Concepts"},
        {"id": 2, "question_text": "Which Python library is primarily used for data manipulation?", "options": ["NumPy", "Pandas", "Matplotlib", "Scikit-learn"], "correct_answer": "Pandas", "difficulty": "easy", "points": 10, "skill": "Python"},
        {"id": 3, "question_text": "What is the output layer activation function typically used for binary classification?", "options": ["ReLU", "Softmax", "Sigmoid", "Tanh"], "correct_answer": "Sigmoid", "difficulty": "medium", "points": 15, "skill": "Deep Learning"},
        {"id": 4, "question_text": "What does 'gradient descent' optimize in neural networks?", "options": ["Accuracy", "Loss function", "Learning rate", "Batch size"], "correct_answer": "Loss function", "difficulty": "medium", "points": 15, "skill": "Mathematics"},
        {"id": 5, "question_text": "What is a confusion matrix used for?", "options": ["Data preprocessing", "Evaluating classification models", "Feature engineering", "Hyperparameter tuning"], "correct_answer": "Evaluating classification models", "difficulty": "easy", "points": 10, "skill": "ML Concepts"},
        {"id": 6, "question_text": "What is the difference between supervised and unsupervised learning?", "options": ["Supervised uses labeled data; unsupervised doesn't", "Supervised is faster", "Unsupervised uses more data", "No difference"], "correct_answer": "Supervised uses labeled data; unsupervised doesn't", "difficulty": "easy", "points": 10, "skill": "ML Concepts"},
        {"id": 7, "question_text": "Which algorithm is used in Random Forest?", "options": ["Gradient Descent", "Bagging with Decision Trees", "Boosting", "SVM"], "correct_answer": "Bagging with Decision Trees", "difficulty": "medium", "points": 15, "skill": "ML Algorithms"},
        {"id": 8, "question_text": "What does LSTM stand for?", "options": ["Long Short-Term Memory", "Large Scale Training Method", "Linear Sequential Transfer Model", "Layered Sequence Training Module"], "correct_answer": "Long Short-Term Memory", "difficulty": "medium", "points": 15, "skill": "Deep Learning"},
        {"id": 9, "question_text": "Which metric is most suitable for imbalanced datasets?", "options": ["Accuracy", "F1-Score", "MSE", "R-squared"], "correct_answer": "F1-Score", "difficulty": "hard", "points": 20, "skill": "ML Evaluation"},
        {"id": 10, "question_text": "What is transfer learning?", "options": ["Moving data between servers", "Using a pre-trained model on a new task", "Learning from multiple teachers", "Transferring weights between layers"], "correct_answer": "Using a pre-trained model on a new task", "difficulty": "medium", "points": 15, "skill": "Deep Learning"},
    ],
    "Web Development": [
        {"id": 11, "question_text": "What does CSS stand for?", "options": ["Cascading Style Sheets", "Computer Style System", "Creative Style Structure", "Coded Style Sheets"], "correct_answer": "Cascading Style Sheets", "difficulty": "easy", "points": 10, "skill": "CSS"},
        {"id": 12, "question_text": "What is the purpose of the 'useEffect' hook in React?", "options": ["To manage component state", "To perform side effects in functional components", "To create class components", "To handle forms"], "correct_answer": "To perform side effects in functional components", "difficulty": "medium", "points": 15, "skill": "React"},
        {"id": 13, "question_text": "What HTTP status code represents a successful POST request?", "options": ["200", "201", "204", "301"], "correct_answer": "201", "difficulty": "easy", "points": 10, "skill": "REST APIs"},
        {"id": 14, "question_text": "What is the difference between 'let' and 'var' in JavaScript?", "options": ["No difference", "let is block-scoped; var is function-scoped", "var is newer", "let is global"], "correct_answer": "let is block-scoped; var is function-scoped", "difficulty": "medium", "points": 15, "skill": "JavaScript"},
        {"id": 15, "question_text": "What is a REST API?", "options": ["A database", "An architectural style for web services", "A programming language", "A frontend framework"], "correct_answer": "An architectural style for web services", "difficulty": "easy", "points": 10, "skill": "REST APIs"},
        {"id": 16, "question_text": "Which of these is NOT a valid CSS display value?", "options": ["block", "inline-flex", "grid", "float"], "correct_answer": "float", "difficulty": "medium", "points": 15, "skill": "CSS"},
        {"id": 17, "question_text": "What is webpack used for?", "options": ["Database management", "Module bundling", "CSS styling", "Testing"], "correct_answer": "Module bundling", "difficulty": "medium", "points": 15, "skill": "Build Tools"},
        {"id": 18, "question_text": "What does CORS stand for?", "options": ["Cross-Origin Resource Sharing", "Client-Origin Request System", "Cached Object Retrieval Service", "Cross-Origin Request Security"], "correct_answer": "Cross-Origin Resource Sharing", "difficulty": "medium", "points": 15, "skill": "Web Security"},
        {"id": 19, "question_text": "What is the Virtual DOM in React?", "options": ["A real browser DOM", "A lightweight copy of the real DOM for performance", "A CSS styling concept", "A database concept"], "correct_answer": "A lightweight copy of the real DOM for performance", "difficulty": "medium", "points": 15, "skill": "React"},
        {"id": 20, "question_text": "What is SQL injection?", "options": ["Adding SQL features", "A database optimization technique", "A security vulnerability that executes malicious SQL", "A type of database join"], "correct_answer": "A security vulnerability that executes malicious SQL", "difficulty": "hard", "points": 20, "skill": "Web Security"},
    ],
    "Data Science": [
        {"id": 21, "question_text": "What is the median of [3, 1, 4, 1, 5, 9, 2, 6]?", "options": ["3.5", "4", "3", "4.5"], "correct_answer": "3.5", "difficulty": "easy", "points": 10, "skill": "Statistics"},
        {"id": 22, "question_text": "What does PCA stand for?", "options": ["Partial Correlation Analysis", "Principal Component Analysis", "Predictive Cluster Algorithm", "Process Control Application"], "correct_answer": "Principal Component Analysis", "difficulty": "medium", "points": 15, "skill": "ML"},
        {"id": 23, "question_text": "What SQL clause is used to filter grouped results?", "options": ["WHERE", "HAVING", "GROUP BY", "FILTER"], "correct_answer": "HAVING", "difficulty": "medium", "points": 15, "skill": "SQL"},
        {"id": 24, "question_text": "Which chart type is best for showing correlations between two variables?", "options": ["Bar chart", "Pie chart", "Scatter plot", "Line chart"], "correct_answer": "Scatter plot", "difficulty": "easy", "points": 10, "skill": "Visualization"},
        {"id": 25, "question_text": "What is the purpose of normalization in data preprocessing?", "options": ["To remove duplicates", "To scale features to a common range", "To visualize data", "To encode categorical variables"], "correct_answer": "To scale features to a common range", "difficulty": "medium", "points": 15, "skill": "Data Processing"},
    ],
    "Cybersecurity": [
        {"id": 31, "question_text": "What is a man-in-the-middle attack?", "options": ["An attack where someone intercepts communication between two parties", "A brute force attack", "A phishing attack", "A DDoS attack"], "correct_answer": "An attack where someone intercepts communication between two parties", "difficulty": "medium", "points": 15, "skill": "Security Concepts"},
        {"id": 32, "question_text": "What does 'least privilege' principle mean?", "options": ["Users get minimal required permissions", "Users get all permissions", "Admins have no privileges", "Systems are restricted"], "correct_answer": "Users get minimal required permissions", "difficulty": "easy", "points": 10, "skill": "Security Principles"},
        {"id": 33, "question_text": "What is a firewall?", "options": ["A type of virus", "A network security system that monitors traffic", "An encryption method", "A VPN service"], "correct_answer": "A network security system that monitors traffic", "difficulty": "easy", "points": 10, "skill": "Networking"},
        {"id": 34, "question_text": "What does XSS stand for?", "options": ["Cross-Site Scripting", "Extended Security System", "External Script Server", "Cross-System Security"], "correct_answer": "Cross-Site Scripting", "difficulty": "medium", "points": 15, "skill": "Web Security"},
        {"id": 35, "question_text": "What is the purpose of a VPN?", "options": ["Speed up internet", "Create secure encrypted tunnel over public networks", "Block websites", "Manage databases"], "correct_answer": "Create secure encrypted tunnel over public networks", "difficulty": "easy", "points": 10, "skill": "Networking"},
    ],
    "Cloud Computing": [
        {"id": 41, "question_text": "What is Infrastructure as Code (IaC)?", "options": ["Writing code on servers", "Managing infrastructure through machine-readable config files", "A type of cloud service", "A programming language"], "correct_answer": "Managing infrastructure through machine-readable config files", "difficulty": "medium", "points": 15, "skill": "DevOps"},
        {"id": 42, "question_text": "What is the difference between IaaS, PaaS, and SaaS?", "options": ["All are the same", "IaaS=infrastructure, PaaS=platform, SaaS=software as a service", "Only naming conventions differ", "Different pricing models"], "correct_answer": "IaaS=infrastructure, PaaS=platform, SaaS=software as a service", "difficulty": "medium", "points": 15, "skill": "Cloud Concepts"},
        {"id": 43, "question_text": "What is a Docker container?", "options": ["A virtual machine", "A lightweight portable application package", "A database", "A networking protocol"], "correct_answer": "A lightweight portable application package", "difficulty": "easy", "points": 10, "skill": "Docker"},
        {"id": 44, "question_text": "What is Kubernetes used for?", "options": ["Database management", "Container orchestration", "Network security", "Code compilation"], "correct_answer": "Container orchestration", "difficulty": "medium", "points": 15, "skill": "Kubernetes"},
        {"id": 45, "question_text": "What is an S3 bucket in AWS?", "options": ["A database service", "An object storage service", "A compute service", "A networking service"], "correct_answer": "An object storage service", "difficulty": "easy", "points": 10, "skill": "AWS"},
    ],
    "Mobile Development": [
        {"id": 51, "question_text": "What is Flutter?", "options": ["A JavaScript framework", "Google's UI toolkit for cross-platform apps", "An iOS-only framework", "A database for mobile"], "correct_answer": "Google's UI toolkit for cross-platform apps", "difficulty": "easy", "points": 10, "skill": "Flutter"},
        {"id": 52, "question_text": "What language is primarily used for iOS development?", "options": ["Java", "Kotlin", "Swift", "Dart"], "correct_answer": "Swift", "difficulty": "easy", "points": 10, "skill": "iOS"},
        {"id": 53, "question_text": "What is the Android Activity lifecycle?", "options": ["A single method call", "A series of states an Activity goes through", "A UI component", "A database pattern"], "correct_answer": "A series of states an Activity goes through", "difficulty": "medium", "points": 15, "skill": "Android"},
    ],
    "Blockchain": [
        {"id": 61, "question_text": "What is a smart contract?", "options": ["A legal document", "Self-executing code on a blockchain", "A cryptocurrency wallet", "A mining algorithm"], "correct_answer": "Self-executing code on a blockchain", "difficulty": "easy", "points": 10, "skill": "Smart Contracts"},
        {"id": 62, "question_text": "What consensus mechanism does Bitcoin use?", "options": ["Proof of Stake", "Proof of Work", "Delegated Proof of Stake", "Proof of Authority"], "correct_answer": "Proof of Work", "difficulty": "medium", "points": 15, "skill": "Blockchain Concepts"},
        {"id": 63, "question_text": "What is Solidity?", "options": ["A database language", "A programming language for Ethereum smart contracts", "A cryptocurrency", "A blockchain platform"], "correct_answer": "A programming language for Ethereum smart contracts", "difficulty": "easy", "points": 10, "skill": "Solidity"},
    ],
    "Game Development": [
        {"id": 71, "question_text": "What is a game loop?", "options": ["A bug in a game", "The core cycle that processes input, updates, and renders a game", "A type of level design", "A multiplayer feature"], "correct_answer": "The core cycle that processes input, updates, and renders a game", "difficulty": "easy", "points": 10, "skill": "Game Concepts"},
        {"id": 72, "question_text": "Which language does Unity primarily use?", "options": ["C++", "Python", "C#", "Java"], "correct_answer": "C#", "difficulty": "easy", "points": 10, "skill": "Unity"},
        {"id": 73, "question_text": "What is a sprite in game development?", "options": ["A 3D model", "A 2D bitmap image used in games", "A sound effect", "A physics engine"], "correct_answer": "A 2D bitmap image used in games", "difficulty": "easy", "points": 10, "skill": "Game Concepts"},
    ],
}

ROADMAPS = {
    "ML Engineer": {
        "duration_weeks": 24,
        "steps": [
            {"id": 1, "title": "Python Fundamentals", "description": "Master Python basics, data structures, OOP", "week": "1-2"},
            {"id": 2, "title": "Mathematics for ML", "description": "Linear algebra, calculus, probability, statistics", "week": "3-5"},
            {"id": 3, "title": "Data Manipulation", "description": "NumPy, Pandas, data cleaning and preprocessing", "week": "6-7"},
            {"id": 4, "title": "ML Fundamentals", "description": "Supervised learning, regression, classification, clustering", "week": "8-11"},
            {"id": 5, "title": "Deep Learning", "description": "Neural networks, CNNs, RNNs with PyTorch/TensorFlow", "week": "12-16"},
            {"id": 6, "title": "MLOps", "description": "Model deployment, monitoring, CI/CD for ML", "week": "17-20"},
            {"id": 7, "title": "Projects & Portfolio", "description": "Build 3 end-to-end ML projects", "week": "21-24"},
        ],
        "resources": [
            {"title": "fast.ai", "url": "https://fast.ai", "type": "course"},
            {"title": "Hands-On Machine Learning", "url": "https://oreilly.com", "type": "book"},
            {"title": "Kaggle", "url": "https://kaggle.com", "type": "practice"},
            {"title": "Papers With Code", "url": "https://paperswithcode.com", "type": "research"},
        ],
    },
    "Full Stack Developer": {
        "duration_weeks": 20,
        "steps": [
            {"id": 1, "title": "HTML & CSS", "description": "Semantic HTML, CSS fundamentals, responsive design", "week": "1-2"},
            {"id": 2, "title": "JavaScript", "description": "ES6+, async/await, DOM manipulation", "week": "3-5"},
            {"id": 3, "title": "React", "description": "Components, hooks, state management, routing", "week": "6-9"},
            {"id": 4, "title": "Backend Development", "description": "Node.js/Python, REST APIs, authentication", "week": "10-13"},
            {"id": 5, "title": "Databases", "description": "SQL, PostgreSQL, MongoDB basics", "week": "14-16"},
            {"id": 6, "title": "Deployment", "description": "Docker, cloud platforms, CI/CD pipelines", "week": "17-18"},
            {"id": 7, "title": "Projects", "description": "Build 2 full-stack applications", "week": "19-20"},
        ],
        "resources": [
            {"title": "The Odin Project", "url": "https://theodinproject.com", "type": "course"},
            {"title": "MDN Web Docs", "url": "https://developer.mozilla.org", "type": "reference"},
            {"title": "FreeCodeCamp", "url": "https://freecodecamp.org", "type": "course"},
        ],
    },
    "Data Scientist": {
        "duration_weeks": 20,
        "steps": [
            {"id": 1, "title": "Python & Statistics", "description": "Python, probability, statistical testing", "week": "1-3"},
            {"id": 2, "title": "SQL & Databases", "description": "Querying, aggregation, window functions", "week": "4-5"},
            {"id": 3, "title": "EDA & Visualization", "description": "Pandas, Matplotlib, Seaborn, Tableau", "week": "6-8"},
            {"id": 4, "title": "Machine Learning", "description": "Supervised/unsupervised ML, feature engineering", "week": "9-14"},
            {"id": 5, "title": "Communication", "description": "Storytelling with data, dashboards, reports", "week": "15-17"},
            {"id": 6, "title": "Capstone Projects", "description": "End-to-end data science projects", "week": "18-20"},
        ],
        "resources": [
            {"title": "Kaggle Learn", "url": "https://kaggle.com/learn", "type": "course"},
            {"title": "DataCamp", "url": "https://datacamp.com", "type": "course"},
        ],
    },
}


def get_questions_for_domain(domain_name: str, limit: int = 10) -> List[Dict]:
    questions = QUESTION_BANK.get(domain_name, [])
    return questions[:limit]


def get_roadmap_for_role(role: str) -> Dict:
    return ROADMAPS.get(role, ROADMAPS.get("Full Stack Developer"))
