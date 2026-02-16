import subprocess
import shutil
from pathlib import Path
import uuid


def clone_repo(repo_url: str):
    """
    Clone GitHub repository into a temporary folder
    """
    temp_dir = Path(f"./repo_{uuid.uuid4().hex}")

    print("Cloning repo...")
    subprocess.run(
        ["git", "clone", repo_url, str(temp_dir)],
        check=True
    )

    return temp_dir


def update_file(repo_dir: Path, file_path: str, new_content: str):
    """
    Overwrite a file with rewritten AI output
    """
    target_file = repo_dir / file_path

    if not target_file.exists():
        raise FileNotFoundError("File not found inside repo")

    print(f"✍️ Updating file: {file_path}")
    target_file.write_text(new_content)


def commit_and_push(repo_dir: Path, message="AI CodeRefine Update"):
    """
    Commit changes and push back to GitHub
    """

    print("📌 Adding changes...")
    subprocess.run(["git", "add", "."], cwd=repo_dir, check=True)

    print("📌 Committing...")
    subprocess.run(
        ["git", "commit", "-m", message],
        cwd=repo_dir,
        check=True
    )

    print("🚀 Pushing to GitHub...")
    subprocess.run(
        ["git", "push"],
        cwd=repo_dir,
        check=True
    )


def cleanup(repo_dir: Path):
    """
    Delete temporary repo folder
    """
    shutil.rmtree(repo_dir, ignore_errors=True)
    print("🧹 Cleaned up repo folder")
