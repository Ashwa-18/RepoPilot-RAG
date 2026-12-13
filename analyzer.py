from github import Github
import os
import re
from dotenv import load_dotenv
from typing import Dict, List, Optional

# Load environment variables
load_dotenv()


class RepositoryAnalyzer:
    """
    GitHub repositories ko analyze karta h

    Kya nikalta h:
    - Python files count
    - Notebook files count
    - Datasets (CSV, JSON, etc)
    - Models (PKL, H5, etc)
    - Libraries (from requirements.txt)
    - Best accuracy (from code)
    """

    def __init__(self):
        """Initialize with GitHub connection"""
        # .env se token lo
        token = os.getenv("GITHUB_TOKEN", "")

        # Token se GitHub connection banao
        # Agar token h to use kro, nahi to without token connect kro
        self.github = Github(token) if token else Github()

    # =====================================================
    # MAIN FUNCTION - Ye call hoga
    # =====================================================

    def analyze(self, github_url: str) -> Dict:
        """
        Main function - GitHub URL analyze kro

        Input: https://github.com/pandas-dev/pandas
        Output: {
            "repo_name": "pandas-dev/pandas",
            "python_files": 450,
            "notebooks": 12,
            "datasets": ["data.csv"],
            "models": ["model.pkl"],
            "libraries": ["numpy", "pandas"],
            "best_accuracy": 0.95
        }
        """
        try:
            # URL se owner aur repo name nikalo
            owner, repo_name = github_url.rstrip("/").split("/")[-2:]

            # GitHub se repo fetch kro
            repo = self.github.get_user(owner).get_repo(repo_name)
            code_files = {}
            for item in self._iterate_files(repo, path="", max_depth=5):
              if item.type == "file" and self._is_code_file(item.name):
                try:
                    code_files[item.path] = item.decoded_content.decode('utf-8')
                except:
                    pass

            # I Called All helper functions to get the analysis data
            return {
                "repo_name": repo.full_name,
                "python_files": self._count_python_files(repo),
                "notebooks": self._count_notebooks(repo),
                "datasets": self._find_datasets(repo),
                "models": self._find_models(repo),
                "libraries": self._detect_libraries(repo),
                "best_accuracy": self._find_accuracy(repo),
                "stars": self._get_github_stats(repo)["stars"],
                "forks": self._get_github_stats(repo)["forks"],
                "created_at": self._get_github_stats(repo)["created_at"],
                "updated_at": self._get_github_stats(repo)["updated_at"],
                "repo_size_mb": self._get_repo_size(repo),
                "total_files": self._get_file_statistics(repo)["total_files"],
                "total_lines": self._get_file_statistics(repo)["total_lines"],
                "language_breakdown": self._get_language_breakdown(repo),
                "code_files": code_files,
            }

        except Exception as e:
            # Error aaye to return kro
            return {"error": f"Failed to analyze repository: {str(e)}"}

    # =====================================================
    # HELPER FUNCTIONS - Specific tasks
    # =====================================================

    def _count_python_files(self, repo) -> int:
        """
        Python files (.py) count kro

        Example:
            train.py ✓
            model.py ✓
            utils.py ✓
            data.csv ✗ (nahi count)
            README.md ✗ (nahi count)
        """
        count = 0
        try:
            # Repo ke saare files iterate kro
            for item in self._iterate_files(repo):
                # Agar .py file h to count badhao
                if item.name.endswith(".py"):
                    count += 1
        except:
            pass

        return count

    def _count_notebooks(self, repo) -> int:
        """
        Jupyter Notebook files (.ipynb) count kro

        Example:
            analysis.ipynb ✓
            exploration.ipynb ✓
            train.py ✗ (nahi count)
        """
        count = 0
        try:
            for item in self._iterate_files(repo):
                # Agar .ipynb file h
                if item.name.endswith(".ipynb"):
                    count += 1
        except:
            pass

        return count

    def _find_datasets(self, repo) -> List[str]:
        """
        Dataset files find kro

        Extensions: .csv, .json, .parquet, .xlsx, .h5, .feather, .sqlite, .db

        Example:
            data/train.csv → add
            data/test.json → add
            models/model.pkl → nahi (ye model h)
            train.py → nahi (ye code h)
        """
        datasets = []
        # Ye extensions dataset ke hote hain
        extensions = [
            ".csv",
            ".json",
            ".parquet",
            ".xlsx",
            ".h5",
            ".feather",
            ".sqlite",
            ".db",
        ]

        try:
            for item in self._iterate_files(repo):
                # Agar koi dataset extension match kare
                if any(item.name.endswith(ext) for ext in extensions):
                    datasets.append(item.name)
        except:
            pass

        # Top 5 return kro (bohot sare ho sakte hain)
        return datasets[:5]

    def _find_models(self, repo) -> List[str]:
        """
        ML Model files find kro

        Extensions: .pkl, .h5, .pth, .joblib, .onnx, .pb, .keras

        Example:
            models/model.pkl → add
            models/bert.h5 → add
            data.csv → nahi (ye dataset h)
            train.py → nahi (ye code h)
        """
        models = []
        # Ye extensions trained models ke hote hain
        extensions = [".pkl", ".h5", ".pth", ".joblib", ".onnx", ".pb", ".keras"]

        try:
            for item in self._iterate_files(repo):
                if any(item.name.endswith(ext) for ext in extensions):
                    models.append(item.name)
        except:
            pass

        # Top 5 return kro
        return models[:5]

    def _detect_libraries(self, repo) -> List[str]:
        """
        Libraries detect kro requirements.txt se

        Example requirements.txt:
            numpy==1.20.0 → "numpy"
            pandas>=1.0.0 → "pandas"
            scikit-learn==0.24 → "scikit-learn"
            # matplotlib → ignore (comment h)
        """
        libraries = set()  # Set use karte hain (duplicates avoid)

        try:
            # requirements.txt fetch kro
            req_file = repo.get_contents("requirements.txt")

            # Line by line read kro
            for line in req_file.decoded_content.decode().split("\n"):
                # Package name extract kro
                # "numpy==1.20.0" → "numpy"
                # "pandas>=1.0.0" → "pandas"
                lib = line.split("==")[0].split(">=")[0].split("<")[0].strip()

                # Valid library h aur comment nahi h
                if lib and not lib.startswith("#"):
                    libraries.add(lib)
        except:
            # requirements.txt nahi mila
            pass

        # Top 10 return kro
        return sorted(list(libraries))[:10]

    def _find_accuracy(self, repo) -> Optional[float]:
        """
        Accuracy metric find kro code me

        Search patterns:
            accuracy = 0.95
            accuracy: 0.92
            accuracy_score = 0.88

        Example code:
            model = train()
            accuracy = 0.95  ← Ye find hona chahiye
            print(accuracy)
        """
        try:
            # Repo ke saare Python files iterate kro
            for item in self._iterate_files(repo):
                if item.name.endswith(".py"):
                    try:
                        # File content padho
                        content = item.decoded_content.decode()

                        # Regex pattern: "accuracy = 0.95" ya "accuracy: 0.92" etc
                        # \s* = spaces (koi bhi)
                        # [=:] = equals ya colon
                        # ([0-9.]+) = number capture kro
                        match = re.search(
                            r"accuracy\s*[=:]\s*([0-9.]+)",
                            content,
                            re.IGNORECASE,  # Case insensitive
                        )

                        if match:
                            # Number extract kro
                            val = float(match.group(1))

                            # Check: 0 se 1 ke beech hona chahiye
                            if 0 < val <= 1:
                                return int(val * 100)
                    except:
                        # Ye file parse nahi ho saki
                        pass
        except:
            pass

        # Accuracy nahi mila
        return None

    def _get_github_stats(self, repo) -> Dict:
        """GitHub stats nikalo - Stars, Forks, Dates"""
        try:
            return {
                "stars": repo.stargazers_count,
                "forks": repo.forks_count,
                "created_at": repo.created_at.strftime("%Y-%m-%d"),
                "updated_at": repo.updated_at.strftime("%Y-%m-%d"),
            }
        except:
            return {
                "stars": 0,
                "forks": 0,
                "created_at": "N/A",
                "updated_at": "N/A",
            }

    def _get_repo_size(self, repo) -> float:
        """Extract repo size in MB (GitHub API returns size in KB)"""
        try:
            size_kb = repo.size
            if size_kb:
                return round(size_kb / 1024, 2)
        except:
            pass
        return 0.0

    def _get_file_statistics(self, repo) -> Dict:
        """Extract file statistics - total files and lines of code"""
        total_files = 0
        total_lines = 0

        try:
            for item in self._iterate_files(repo):
                total_files += 1
                if item.name.endswith(".py"):
                    try:
                        if item.size < 1000000:  # Skip large files
                            content = item.decoded_content.decode()
                            total_lines += content.count("\n")
                    except:
                        pass
        except:
            pass

        return {
            "total_files": total_files,
            "total_lines": total_lines,
        }

    def _get_language_breakdown(self, repo) -> Dict:
        """Language breakdown nikalo (percentages)"""
        try:
            languages = repo.get_languages()
            total_bytes = sum(languages.values())

            breakdown = {}
            if total_bytes > 0:
                for lang, bytes_count in languages.items():
                    percentage = round((bytes_count / total_bytes) * 100, 1)
                    breakdown[lang] = percentage

            # Sort by percentage (highest first)
            return dict(
                sorted(
                    breakdown.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            )
        except:
            return {}
    # =====================================================
    # NEW METHOD - Code files filtering
    # =====================================================

    def _is_code_file(self, filename: str) -> bool:
        """
        Check if file is a code file to index for RAG.
        
        Code extensions check karte hain - 
        Programming languages, markup, config etc
        
        Example:
            train.py → True ✓
            model.h5 → False ✗
            script.js → True ✓
            data.csv → False ✗
        """
        code_extensions = {
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', 
            '.go', '.rs', '.rb', '.php', '.cs', '.swift', '.kt', '.scala',
            '.sql', '.html', '.css', '.json', '.yaml', '.yml', '.toml',
            '.xml', '.sh', '.bash', '.md', '.txt'
        }
        return any(filename.endswith(ext) for ext in code_extensions)

    # =====================================================
    # UTILITY FUNCTION - Files iterate karna
    # =====================================================

    def _iterate_files(self, repo, path="", max_depth=5, current_depth=0):
        """
        Recursively iterate through all files in repo

        Folder structure:
        repo/
        ├── file1.py → yield
        ├── folder1/
        │   ├── file2.py → yield
        │   └── file3.csv → yield
        └── folder2/
            └── file4.pkl → yield

        Ye function recursively sab files yield karta h
        """
        if current_depth >= max_depth:
            return
        try:
            # Ye path ka content fetch kro
            contents = repo.get_contents(path)

            # Each item check kro
            for item in contents:
                if item.type == "file":
                    # File h to yield kro (caller ko de do)
                    yield item
                else:
                    # Directory h to andar enter kro (recursive)
                    yield from self._iterate_files(
                        repo, item.path, max_depth, current_depth + 1
                    )
        except:
            # Permission error ya empty folder
            pass