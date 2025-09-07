from pydriller import Repository
import csv

def is_bug_fix_commit(message):
    bug_keywords = ["fix", "bug", "error", "issue", "repair", "correct", "patch"]
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in bug_keywords)

def main():
    repo_path = "./ParlAI"  # Path to the cloned repo
    output_file = "bug_fix_commits.csv"

    with open(output_file, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Hash", "Message", "Parent Hashes", "Is Merge Commit", "Modified Files"])

        for commit in Repository(repo_path).traverse_commits():
            if is_bug_fix_commit(commit.msg):
                commit_hash = commit.hash
                parent_hashes = [p for p in commit.parents]
                is_merge = len(commit.parents) > 1
                modified_files = [mod.new_path if mod.new_path else mod.old_path for mod in commit.modifications]

                writer.writerow([
                    commit_hash,
                    commit.msg.strip(),
                    ";".join(parent_hashes),
                    is_merge,
                    ";".join(filter(None, modified_files))  # remove Nones
                ])

    print(f"Bug-fix commits saved to {output_file}")

if __name__ == "__main__":
    main()
