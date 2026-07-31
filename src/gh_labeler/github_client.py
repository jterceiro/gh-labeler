"""GitHub API via PyGithub."""

from typing import Dict, List, Set, TypedDict

from github import Github, GithubException


class PRInfo(TypedDict):
    number: int
    title: str
    body: str
    state: str
    author: str
    head_ref: str
    files_changed: int
    additions: int
    deletions: int


class GitHubClient:
    def __init__(self, token: str):
        self.client = Github(token)

    def get_pr_files(self, repo_name: str, pr_number: int) -> List[str]:
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            files = pr.get_files()

            return [f.filename for f in files]

        except GithubException as e:
            raise GithubException(e.status, f"Error fetching PR files: {e.data}", e.headers)

    def get_existing_labels(self, repo_name: str) -> Dict[str, str]:
        try:
            repo = self.client.get_repo(repo_name)
            labels = repo.get_labels()
            return {label.name: label.color for label in labels}

        except GithubException as e:
            raise GithubException(e.status, f"Error fetching labels: {e.data}", e.headers)

    def create_label(self, repo_name: str, label_name: str, color: str = "ededed") -> None:
        try:
            repo = self.client.get_repo(repo_name)
            repo.create_label(name=label_name, color=color, description="")

        except GithubException as e:
            raise GithubException(e.status, f"Error creating label: {e.data}", e.headers)

    def apply_labels(
        self, repo_name: str, pr_number: int, labels: Set[str], create_missing: bool = False
    ) -> None:
        """Add labels to PR. If create_missing=False, raises ValueError for missing labels."""
        if not labels:
            return

        try:
            repo = self.client.get_repo(repo_name)
            existing_labels = self.get_existing_labels(repo_name)
            missing_labels = labels - existing_labels.keys()

            if missing_labels:
                if create_missing:
                    for label_name in missing_labels:
                        self.create_label(repo_name, label_name)
                        print(f"Created missing label: {label_name}")
                else:
                    missing_str = ", ".join(sorted(missing_labels))
                    raise ValueError(
                        f"The following labels do not exist in the repository: {missing_str}\n"
                        f"Please create them in the repository or use --create-missing-labels flag."
                    )

            pr = repo.get_pull(pr_number)
            issue = pr.as_issue()
            current_labels = {label.name for label in issue.labels}
            all_labels = current_labels.union(labels)
            issue.set_labels(*all_labels)

        except ValueError:
            raise
        except GithubException as e:
            raise GithubException(e.status, f"Error applying labels: {e.data}", e.headers)

    def get_pr_info(self, repo_name: str, pr_number: int) -> PRInfo:
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)

            head_ref = getattr(pr.head, "ref", None) if pr.head else None
            if head_ref is None:
                head_ref = ""
            head_ref = str(head_ref).strip()
            if head_ref.startswith("refs/heads/"):
                head_ref = head_ref[len("refs/heads/") :]

            return {
                "number": pr.number,
                "title": pr.title,
                "body": pr.body or "",
                "state": pr.state,
                "author": pr.user.login,
                "head_ref": head_ref,
                "files_changed": pr.changed_files,
                "additions": pr.additions,
                "deletions": pr.deletions,
            }

        except GithubException as e:
            raise GithubException(e.status, f"Error fetching PR info: {e.data}", e.headers)
