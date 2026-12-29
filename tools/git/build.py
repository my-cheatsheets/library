"""Builds the Git sheet: sheet.json and about.json.

Run from anywhere:  python3 tools/git/build.py
Then check it with: node scripts/check.mjs

Each entry's answer is the command, as text. Code blocks are allowed only in the detail, where
they hold the longer commands and the workflows, to copy: see Changing the text in the README.
"""
import json
import os
import uuid

import drawings

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET_DIR = os.path.join(HERE, "..", "..", "sheets", "git")

IMAGE_SIZE = "fill"
IMAGE_POSITION = "centre"

DISCARDS = "discards work"
REWRITES = "rewrites history"


def code(text):
    """An answer part that holds only a command. Answers can't hold code blocks."""
    return {"text": text}


def block(*lines, title=None, language="bash"):
    """A code block, for a detail: one command a line, in order."""
    b = {"text": "\n".join(lines)}
    if title:
        b["title"] = title
    b["language"] = language
    return {"code": b}


def commands(*lines):
    """An answer that's a list of commands, one per step, to run in order."""
    return {"steps": list(lines)}


def entry(eid, label, answer, detail=None, alt=None, tags=None, image=None):
    """answer: a command string, or a list of parts. detail: a list of strings or parts."""
    e = {"id": eid, "label": label}
    if alt:
        e["alt"] = alt
    if isinstance(answer, str):
        answer = [code(answer)]
    elif isinstance(answer, dict):
        answer = [answer]
    parts = list(answer)
    if image:
        parts.insert(0, {"image": image})
    if tags:
        parts.append({"tags": tags})
    e["answer"] = parts
    if detail:
        e["detail"] = [d if isinstance(d, dict) else {"text": d} for d in detail]
    return e


SECTIONS = [
    {"id": "reading", "title": "Reading this sheet", "entries": [
        entry("placeholders", "Words in <angle brackets>", [{"text": "Replace them, brackets and all, with your own"}], [
            "In git switch <branch>, type the branch's name, such as git switch login-page. "
            "A <commit> can be a commit's hash, or a name for one: see Name a commit.",
        ], alt=["Placeholders", "Angle brackets"]),
        entry("warnings", "Commands that can lose work", [{"text": "Tagged \"discards work\" or \"rewrites history\""}], [
            "Discards work: changes that were never committed are deleted, and Git can't get them back.",
            "Rewrites history: commits are replaced or removed. Your own copy can usually be recovered with the reflog "
            "(see Undoing things), but if the commits were pushed, other people's copies no longer match. "
            "Only do it to commits nobody else has.",
        ], alt=["Danger", "Destructive commands", "Safe after pushing"]),
        entry("switch-restore", "git switch and git restore, or git checkout?", [{"text": "This sheet uses git switch and git restore"}], [
            "They arrived in Git 2.23, in 2019, and split git checkout's two jobs in two: git switch changes branch, "
            "git restore puts files back. git checkout still does both, and older guides use it, so each entry gives "
            "the checkout form too.",
        ], alt=["git checkout", "Checkout", "Old commands"]),
        entry("versions", "Which Git this is for", [{"text": "Git 2.23 or later. Written for Git 2.56"}], [
            "Check yours with git --version. Every command here works the same on Windows, macOS and Linux. "
            "On Windows, use Git Bash or PowerShell.",
        ], alt=["Version", "git --version"]),
        entry("help", "Get help on a command", "git help <command>", [
            "Opens the full manual page, such as git help commit.",
            block("git <command> -h"),
            "Prints a short summary of the options in the terminal instead.",
        ], alt=["Help", "Manual", "man page", "Options"]),
    ]},
    {"id": "how-git-works", "title": "How Git keeps your work", "entries": [
        entry("four-places", "The four places your work lives", [
            {"text": "Your files, the staging area, your repository and the remote"},
        ], [
            "Left to right in the picture: your files (the working tree), the staging area (the index), your local "
            "repository, and the remote, such as GitHub.",
            "git add copies a change into the staging area, git commit saves everything staged as a commit, and git "
            "push sends your commits to the remote. git pull brings other people's commits back down into your files.",
            "Until you commit, a change exists only in your files, and only Git commands that say they discard work can lose it.",
        ], alt=["Working tree", "Working directory", "Index", "Staging area", "Repository", "Remote"], image="places"),
        entry("commit-concept", "A commit", [{"text": "A saved snapshot of every file, with a message, author and date"}], [
            "Each commit points back to the one before it (its parent), so the commits form a history. Each has a "
            "unique hash, such as 3f2a9c1, made from its contents.",
            "Commits are only on your computer until you push them.",
        ], alt=["Commit", "Snapshot", "Hash", "SHA"]),
        entry("branch-concept", "A branch", [{"text": "A name that points at a commit, and moves on as you commit"}], [
            "Making a branch is quick and cheap: it's just a name. Work on one branch doesn't change another until you merge.",
            "Most repositories have a main branch called main, or in older ones master.",
        ], alt=["Branch", "main", "master"]),
        entry("head-concept", "HEAD", [{"text": "The commit you're on now, usually the tip of your current branch"}], [
            "Detached HEAD means you're on a commit, not a branch: see Look at an old commit.",
        ], alt=["Detached HEAD", "Current commit"]),
        entry("remote-concept", "origin and upstream", [{"text": "origin: the remote you cloned from"}], [
            "A remote is another copy of the repository, usually on a server such as GitHub, GitLab or Bitbucket. "
            "git clone names it origin.",
            "A branch's upstream is the remote branch it pushes to and pulls from, such as origin/main. "
            "origin/main is your copy of what origin's main was when you last fetched.",
        ], alt=["origin", "Remote", "Upstream", "Tracking branch", "origin/main"]),
        entry("name-a-commit", "Name a commit", [
            code("HEAD~1"), code("HEAD~3"), code("3f2a9c1"),
        ], [
            "HEAD~1 is the commit before the one you're on, HEAD~3 is three before. HEAD^ means the same as HEAD~1.",
            "A hash only needs its first 7 or so characters, as long as no other commit starts the same. "
            "git log --oneline shows them.",
            "A branch or tag name, such as main or v1.0.0, means the commit it points at.",
        ], alt=["HEAD~1", "HEAD^", "Commit hash", "Refer to a commit", "Relative commit"]),
    ]},
    {"id": "setting-up", "title": "Setting up", "entries": [
        entry("set-name", "Set your name", 'git config --global user.name "<Your Name>"', [
            block('git config --global user.name "<Your Name>"'),
            "Every commit records it. --global sets it for every repository on this computer. Leave out --global, "
            "inside a repository, to use a different name in just that one.",
        ], alt=["user.name", "Configure name", "Author name"]),
        entry("set-email", "Set your email", 'git config --global user.email "<you@example.com>"', [
            block('git config --global user.email "<you@example.com>"'),
            "Every commit records it, and anyone who can see the repository can read it. GitHub and GitLab give you a "
            "private no-reply address to use instead, in your account's email settings.",
        ], alt=["user.email", "Configure email", "Author email", "noreply"]),
        entry("default-branch", "Name the first branch of new repositories main", "git config --global init.defaultBranch main", [
            block("git config --global init.defaultBranch main"),
            "From Git 2.28. Without it, git init still calls the first branch master. Git 3.0 is planned to change "
            "that default to main.",
            "This only affects new repositories. To rename a branch, see Branches.",
        ], alt=["init.defaultBranch", "master", "main", "Default branch name"]),
        entry("set-editor", "Choose the editor for commit messages", 'git config --global core.editor "nano"', [
            block('git config --global core.editor "nano"'),
            "Git opens it when it needs a message, such as for git commit without -m. The default is often Vim: "
            "to get out of it, press Esc, then type :wq and Enter to save, or :q! to give up.",
            block('git config --global core.editor "code --wait"'),
            "Uses Visual Studio Code. --wait makes Git wait until you close the file.",
        ], alt=["core.editor", "Editor", "Vim", "Exit vim", "Nano", "VS Code"]),
        entry("pull-setting", "Choose what pull does when both sides have new commits", "git config --global pull.rebase false", [
            block("git config --global pull.rebase false"),
            "false merges the remote's commits into yours, with a merge commit. true rebases: your commits are "
            "replayed on top of the remote's, keeping the history in a straight line.",
            "With neither set, recent versions of Git stop with \"divergent branches\" and ask you to choose. "
            "Either is fine: teams often agree on one.",
            block("git config --global pull.ff only"),
            "Only pulls when there's nothing to combine, and stops otherwise.",
        ], alt=["pull.rebase", "Divergent branches", "Reconcile", "pull.ff"]),
        entry("list-config", "See your settings, and where each comes from", "git config --list --show-origin", [
            block("git config --list --show-origin"),
            "Global settings are kept in .gitconfig in your home folder, and a repository's own in .git/config.",
        ], alt=["Config", "Settings", ".gitconfig", "git config --list"]),
        entry("init", "Start a repository in the current folder", "git init", [
            "Makes a hidden .git folder, which holds the whole history. Nothing is tracked until you add and commit it.",
            block("git init <folder>"),
            "Makes the folder too.",
        ], alt=["Init", "New repository", "Create repository", "git init"]),
        entry("clone", "Copy a repository from a server", "git clone <url>", [
            "Downloads the whole history into a new folder named after the repository, sets up the remote as "
            "origin, and switches to its main branch.",
            block("git clone <url> <folder>"),
            "Names the folder yourself.",
        ], alt=["Clone", "Download repository", "Copy repository", "git clone"]),
    ]},
    {"id": "everyday", "title": "Everyday work", "entries": [
        entry("status", "What's changed?", "git status", [
            "Lists files that are staged, changed but not staged, and untracked (new to Git), and says how far your "
            "branch is ahead of or behind its upstream, as of your last fetch.",
            block("git status -s"),
            "A short form, one line per file.",
        ], alt=["Status", "Changed files", "git status"]),
        entry("add", "Stage a file", "git add <file>", [
            "Stages the file's changes as they are now, ready for the next commit. A new file starts being tracked. "
            "If you change it again, add it again.",
        ], alt=["Add", "Stage", "Track a new file", "git add"]),
        entry("add-all", "Stage every change", "git add -A", [
            "Stages every new, changed and deleted file in the whole repository. git add . does the same for the "
            "current folder and the folders inside it.",
            "Check git status first, so nothing you didn't mean to commit goes in.",
        ], alt=["Add all", "git add .", "git add --all", "Stage everything"]),
        entry("add-part", "Stage only part of a file", "git add -p", [
            "Shows each change (hunk) in turn. Press y to stage it, n to skip it, s to split it smaller, q to stop, "
            "or ? for the rest. Add a file name to go through just that file.",
        ], alt=["Patch", "git add -p", "git add --patch", "Hunk", "Partial stage", "Interactive add"]),
        entry("commit", "Commit what's staged", 'git commit -m "<message>"', [
            "Saves everything staged as one commit. Without -m, Git opens your editor for the message.",
            "See Good habits for writing a message.",
        ], alt=["Commit", "Save", "git commit"]),
        entry("commit-all", "Stage and commit every change to tracked files", 'git commit -am "<message>"', [
            "Stages changed and deleted files that Git already tracks, then commits. New files aren't included: "
            "git add those first.",
        ], alt=["git commit -a", "Commit all"]),
        entry("amend", "Add a forgotten change to the last commit", commands("git add <file>", "git commit --amend --no-edit"), [
            "Replaces the last commit with one that also has the newly staged changes. --no-edit keeps its message.",
            "Rewrites history: only amend a commit you haven't pushed. If you have, make a new commit instead.",
            block("git add <file>", "git commit --amend --no-edit"),
        ], alt=["Amend", "git commit --amend", "Forgot a file", "Fix the last commit"], tags=[REWRITES]),
        entry("push", "Send your commits to the remote", "git push", [
            "Sends the current branch's new commits to its upstream. If the remote has commits you don't, it's "
            "refused: pull first, then push again.",
            "For a branch that's never been pushed, see Remotes and tags.",
        ], alt=["Push", "Upload", "git push", "Rejected", "non-fast-forward"]),
        entry("pull", "Get the remote's new commits", "git pull", [
            "Fetches, then combines the remote's commits with your branch, by merging or rebasing, as you've set: see "
            "Setting up.",
            "Commit or stash your changes first. If they're in the way, Git stops without changing anything.",
            block("git pull --rebase"),
            "Rebases this time, whatever the setting.",
        ], alt=["Pull", "Update", "Download changes", "git pull"]),
        entry("fetch", "See what's new on the remote, without changing your files", "git fetch", [
            "Downloads new commits and branches into origin/main and the like, but leaves your branches and files "
            "alone. Then compare with git log main..origin/main, or merge when you're ready.",
            block("git fetch --prune"),
            "Also forgets remote branches that have been deleted on the server. Your own branches aren't touched.",
        ], alt=["Fetch", "git fetch", "Prune", "Check for changes"]),
        entry("remove-file", "Delete a file", "git rm <file>", [
            "Deletes it and stages the deletion. Deleting it any other way and then running git add -A does the same.",
        ], alt=["Remove", "Delete", "git rm"]),
        entry("move-file", "Rename or move a file", "git mv <old> <new>", [
            "Renames it and stages the rename. Git spots renames by comparing contents, so renaming it any other way "
            "and staging both changes works too.",
        ], alt=["Rename file", "Move", "git mv"]),
    ]},
    {"id": "branches", "title": "Branches", "entries": [
        entry("list-branches", "List branches", "git branch", [
            "Your local branches, with a * by the current one.",
            block("git branch -a"),
            "Includes the remote's branches, as remotes/origin/….",
            block("git branch -vv"),
            "Shows each branch's last commit, and its upstream, ahead and behind.",
        ], alt=["Branches", "git branch", "Current branch", "Remote branches"]),
        entry("create-switch", "Create a branch and switch to it", "git switch -c <branch>", [
            "Starts it from the commit you're on, and keeps any changes you haven't committed. Add a start point to "
            "begin somewhere else, such as git switch -c hotfix main.",
            block("git checkout -b <branch>", title="Older form"),
        ], alt=["New branch", "git checkout -b", "git switch -c", "Create branch"]),
        entry("switch", "Switch to a branch", "git switch <branch>", [
            "If you have changes that would be overwritten, Git refuses: commit or stash them first. Other changes come with you.",
            "If only the remote has the branch, such as origin/login-page, this makes a local branch that tracks it.",
            block("git checkout <branch>", title="Older form"),
        ], alt=["Change branch", "git checkout", "Check out a branch", "git switch"]),
        entry("switch-back", "Switch back to the branch you were on", "git switch -", [
            "Like cd - in a terminal. Run it again to go back again. git checkout - also works.",
        ], alt=["Previous branch", "git checkout -", "Toggle branch"]),
        entry("create-only", "Create a branch without switching", "git branch <branch>", [
            "Starts it at the commit you're on. Handy for keeping a bookmark before you try something risky.",
        ], alt=["git branch", "Bookmark", "Make a branch"]),
        entry("rename-branch", "Rename the current branch", "git branch -m <new-name>", [
            "To rename another branch, give both names:",
            block("git branch -m <old-name> <new-name>"),
            "This only renames your copy. For a pushed branch, see the next entry.",
        ], alt=["Rename", "git branch -m", "Move branch", "master to main"]),
        entry("rename-remote-branch", "Rename a branch on the remote", commands(
            "git branch -m <old-name> <new-name>",
            "git push -u origin <new-name>",
            "git push origin --delete <old-name>",
        ), [
            block("git branch -m <old-name> <new-name>", "git push -u origin <new-name>",
                  "git push origin --delete <old-name>"),
            "Renames it here, pushes it under the new name, then deletes the old name on the remote. Anyone else using "
            "the branch needs to switch to the new name.",
            "GitHub can also rename a branch on its website, and updates pull requests that merge into it.",
        ], alt=["Rename remote branch", "Rename pushed branch"]),
        entry("delete-branch", "Delete a branch", "git branch -d <branch>", [
            "Refuses if it has commits that aren't merged, so nothing is lost. You can't delete the branch you're on.",
            block("git branch -D <branch>"),
            "Warning: deletes it even if it isn't merged. Its commits can be found for a while with the reflog: see Undoing things.",
        ], alt=["Delete", "Remove branch", "git branch -d", "git branch -D"]),
        entry("delete-remote-branch", "Delete a branch on the remote", "git push origin --delete <branch>", [
            "Deletes it on the server for everyone. Your local branch of the same name stays: delete that with git branch -d. "
            "Other people's clones forget it when they run git fetch --prune.",
            block("git push origin --delete <branch>"),
        ], alt=["Delete remote branch", "git push --delete", "Remove remote branch"]),
        entry("merge", "Merge another branch into this one", "git merge <branch>", [
            "Switch to the branch you want to update first, such as main, then merge the other one in.",
            "In the picture, blue is main and orange is your branch, and a flag marks where each branch points. "
            "If both have new commits, Git makes a merge commit (purple) that joins them. Nothing is rewritten, so "
            "it's safe on a shared branch.",
            "If there's a conflict, see Fix a merge conflict.",
        ], alt=["Merge", "git merge", "Merge commit", "Combine branches"], image="merge"),
        entry("fast-forward", "Fast-forward merge", "git merge <branch>", [
            "If the branch you're on has no new commits of its own, Git just moves it forward to the other branch's "
            "tip (in the picture, both flags end up on the last commit), with no merge commit.",
            block("git merge --no-ff <branch>"),
            "Makes a merge commit anyway, so the history shows the branch was merged.",
            block("git merge --ff-only <branch>"),
            "Only merges if it can fast-forward, and stops otherwise.",
        ], alt=["Fast-forward", "--no-ff", "--ff-only", "No merge commit"], image="fast-forward"),
        entry("rebase", "Rebase: move your branch onto the latest main", "git rebase main", [
            "On your branch, this replays each of your commits on top of main's latest commit, so it's as if you "
            "started from there. The history stays in a straight line, with no merge commit.",
            "In the picture, your commits (orange) are copied as new commits (rings) after main's. The originals "
            "(dashed) are left behind.",
            "Rewrites history: don't rebase commits other people have. After rebasing a branch you've pushed, you "
            "need git push --force-with-lease.",
        ], alt=["Rebase", "git rebase", "Update branch", "Linear history"], tags=[REWRITES], image="rebase"),
        entry("conflict", "Fix a merge conflict", commands("git status", "git add <file>", "git commit"), [
            {"steps": [
                "git status lists the conflicted files, as \"both modified\".",
                "In each, find the lines between <<<<<<< and >>>>>>>. The part above ======= is yours (HEAD), the part "
                "below is theirs. Edit it to what it should be, and delete the three marker lines.",
                "git add each file to mark it fixed.",
                "git commit finishes the merge. In a rebase, run git rebase --continue instead.",
            ]},
            "Many editors, such as VS Code, show the two sides with buttons to choose one.",
        ], alt=["Conflict", "Merge conflict", "<<<<<<<", "Both modified", "Resolve conflict", "Conflict markers"]),
        entry("abort", "Give up on a merge or rebase", "git merge --abort", [
            "Puts everything back as it was before the merge started.",
            block("git rebase --abort"),
            "The same for a rebase.",
        ], alt=["Abort", "Cancel merge", "Cancel rebase", "git merge --abort", "git rebase --abort"]),
        entry("cherry-pick", "Copy one commit onto this branch", "git cherry-pick <commit>", [
            "Makes a new commit here with the same changes as that one, such as a fix from another branch. The "
            "original stays where it was.",
        ], alt=["Cherry-pick", "Copy commit", "git cherry-pick"]),
        entry("detached", "Look at an old commit", "git switch --detach <commit>", [
            block("git switch --detach <commit>"),
            "Puts your files back as they were at that commit, without being on a branch (a detached HEAD). Look "
            "around or run the code, then git switch - to go back.",
            "If you commit here, make a branch for it with git switch -c <branch> before you leave, or the commits "
            "are hard to find.",
            block("git checkout <commit>", title="Older form"),
        ], alt=["Detached HEAD", "Old version", "Go back in time", "git checkout <commit>"]),
    ]},
    {"id": "history", "title": "Looking at history", "entries": [
        entry("log", "Show the history", "git log", [
            "Newest first, with each commit's hash, author, date and message. Press Space for more, q to stop.",
            block("git log -p"),
            "Shows each commit's changes too.",
        ], alt=["Log", "History", "git log"]),
        entry("log-oneline", "Show the history, one line a commit", "git log --oneline", [
            "Just the short hash and the message's first line. Add -n 10 for the last 10 only.",
        ], alt=["One line", "Short log", "git log --oneline"]),
        entry("log-graph", "Show every branch as a graph", "git log --oneline --graph --all", [
            block("git log --oneline --graph --all"),
            "Draws the branches and merges as lines down the left. --all includes every branch, not just the current one.",
        ], alt=["Graph", "Tree", "git log --graph", "Branch diagram"]),
        entry("log-file", "Show a file's history", "git log --follow -p -- <file>", [
            block("git log --follow -p -- <file>"),
            "Every commit that changed the file, with its changes. --follow carries on back past renames. Leave out "
            "-p for just the list.",
        ], alt=["File history", "git log --follow", "Who changed this file"]),
        entry("log-not-merged", "Commits on a branch but not on main", "git log main..<branch>", [
            "Handy before a merge, or to see what you haven't pushed: git log origin/main..main.",
        ], alt=["Unmerged commits", "Unpushed commits", "Compare branches", "Double dot"]),
        entry("log-search", "Find commits by their message", 'git log --grep="<text>"', [
            "Commits whose message includes the text. Add -i to ignore case.",
        ], alt=["Search history", "git log --grep", "Find commit"]),
        entry("log-pickaxe", "Find when some code was added or removed", 'git log -S "<text>"', [
            "Commits that changed how many times the text appears: usually the one that added it and the one that "
            "removed it. Add -p to see the changes.",
        ], alt=["Pickaxe", "git log -S", "Search code history", "When was this added"]),
        entry("diff", "Show changes you haven't staged", "git diff", [
            "Lines starting - were removed, + were added.",
            block("git diff HEAD"),
            "Every change since the last commit, staged or not.",
        ], alt=["Diff", "Changes", "git diff", "Unstaged changes"]),
        entry("diff-staged", "Show changes you've staged", "git diff --staged", [
            "What the next commit will contain. --cached means the same.",
        ], alt=["Staged diff", "git diff --cached", "git diff --staged"]),
        entry("diff-branches", "Compare two branches", "git diff main..<branch>", [
            "The difference between the two branches as they are now. With three dots, git diff main...<branch> "
            "shows only what changed on the branch since it split from main, which is what a pull request shows.",
            "Add -- <file> to compare one file, or --stat for a list of files.",
        ], alt=["Compare branches", "git diff main...", "Diff branches", "Triple dot"]),
        entry("show", "Show one commit", "git show <commit>", [
            "Its message, author, date and changes. With no commit, shows the last one. Add --stat for just the "
            "files it changed.",
            block("git show <commit>:<file>"),
            "Prints the whole file as it was at that commit.",
        ], alt=["Show", "git show", "View commit", "Old version of a file"]),
        entry("blame", "Who last changed each line", "git blame <file>", [
            "Each line with the commit, author and date that last changed it. Then git show <commit> explains why.",
            block("git blame -L 10,20 <file>"),
            "Lines 10 to 20 only.",
        ], alt=["Blame", "Annotate", "git blame", "Who wrote this"]),
    ]},
    {"id": "undoing", "title": "Undoing things", "entries": [
        entry("restore-file", "Throw away changes to a file", "git restore <file>", [
            "Puts the file back as it was last staged or committed. Your changes are gone for good: Git never saved them.",
            "Safe after pushing: yes. It only touches your files.",
            block("git checkout -- <file>", title="Older form"),
        ], alt=["Discard changes", "Revert file", "git checkout --", "Undo changes to a file", "git restore"], tags=[DISCARDS]),
        entry("restore-all", "Throw away all changes you haven't staged", "git restore .", [
            "Every tracked file in this folder and the ones inside it goes back to how it was last staged or "
            "committed. Staged changes and new files stay.",
            "Safe after pushing: yes.",
        ], alt=["Discard all", "git restore .", "git checkout ."], tags=[DISCARDS]),
        entry("unstage", "Unstage a file", "git restore --staged <file>", [
            block("git restore --staged <file>"),
            "Takes the file out of the next commit, but keeps your changes in it. Nothing is lost.",
            block("git reset HEAD <file>", title="Older form"),
        ], alt=["Unstage", "Unadd", "git reset HEAD", "Remove from staging", "git restore --staged"]),
        entry("message", "Change the last commit's message", 'git commit --amend -m "<message>"', [
            "Replaces the last commit with one that has the new message. Anything staged goes into it too.",
            "Safe after pushing: no. If you've pushed it, leave the message.",
            block('git commit --amend -m "<message>"'),
        ], alt=["Reword", "Fix commit message", "Typo in commit message", "git commit --amend"], tags=[REWRITES]),
        entry("reset-soft", "Undo the last commit, keep its changes staged", "git reset --soft HEAD~1", [
            "The commit goes, but its changes stay staged, ready to commit again, perhaps split up or with a better message.",
            "Safe after pushing: no. To undo a pushed commit, revert it.",
        ], alt=["Undo commit", "Uncommit", "git reset --soft", "Undo last commit"], tags=[REWRITES]),
        entry("reset-mixed", "Undo the last commit, keep its changes unstaged", "git reset HEAD~1", [
            "The commit goes, and its changes stay in your files, not staged. This is git reset's default, --mixed.",
            "Safe after pushing: no.",
        ], alt=["Undo commit", "git reset --mixed", "git reset HEAD~1"], tags=[REWRITES]),
        entry("reset-hard", "Throw away the last commit completely", "git reset --hard HEAD~1", [
            "Warning: deletes the last commit, and every uncommitted change in every tracked file. The commit can be "
            "recovered for a while with the reflog. The uncommitted changes can't.",
            "Safe after pushing: no.",
        ], alt=["git reset --hard", "Delete commit", "Remove last commit"], tags=[DISCARDS, REWRITES]),
        entry("reset-hard-head", "Throw away every uncommitted change", "git reset --hard", [
            "Warning: every tracked file goes back to the last commit, staged or not. New untracked files stay: see "
            "Delete untracked files.",
            "Safe after pushing: yes. Commits aren't touched.",
        ], alt=["Start again", "Discard everything", "git reset --hard HEAD"], tags=[DISCARDS]),
        entry("match-remote", "Make your branch exactly match the remote", commands("git fetch", "git reset --hard origin/<branch>"), [
            "Warning: throws away your commits that aren't on the remote, and every uncommitted change. Useful when "
            "your copy is in a mess and you just want the server's. Make a branch first to keep a copy.",
            block("git fetch", "git reset --hard origin/<branch>"),
        ], alt=["Reset to remote", "Match origin", "Start over", "Throw away local commits"], tags=[DISCARDS, REWRITES]),
        entry("revert", "Undo a commit that's been pushed", "git revert <commit>", [
            "Makes a new commit that does the opposite of that one, so nothing is rewritten.",
            "Safe after pushing: yes. This is the way to undo a shared commit.",
            block("git revert -m 1 <merge-commit>"),
            "Reverts a merge, keeping the branch it was merged into (parent 1).",
        ], alt=["Revert", "git revert", "Undo pushed commit", "Back out"]),
        entry("restore-old", "Get a file back as it was in an earlier commit", "git restore --source=<commit> <file>", [
            "Puts that version in your files, replacing any changes you have in it, as a change you can check and commit. Also brings back a deleted file: "
            "use the commit before the one that deleted it, <commit>~1.",
            block("git restore --source=<commit> <file>"),
            block("git checkout <commit> -- <file>", title="Older form"),
        ], alt=["Old version", "Recover deleted file", "Restore file", "--source"], tags=[DISCARDS]),
        entry("move-commit", "Move the last commit to a new branch", commands(
            "git branch <new-branch>",
            "git reset --hard HEAD~1",
            "git switch <new-branch>",
        ), [
            "For when you committed to main by mistake. The new branch keeps the commit, then main goes back one.",
            "Warning: commit or stash any other changes first, as reset --hard throws them away. Only if you haven't pushed.",
            block("git branch <new-branch>", title="1. Keep the commit on a new branch"),
            block("git reset --hard HEAD~1", "git switch <new-branch>", title="2. Once that's worked"),
        ], alt=["Wrong branch", "Committed to main", "Move commit"], tags=[REWRITES]),
        entry("reflog", "Find \"lost\" commits", "git reflog", [
            "Lists every commit HEAD has been on, newest first, including ones from before a reset, rebase, amend or "
            "deleted branch. Find the one you want, as HEAD@{2} or its hash, then bring it back:",
            block("git branch <new-branch> <commit>"),
            "Makes a branch there, which is safe. git reset --hard <commit> moves the current branch there instead.",
            "Git keeps reflog entries for 90 days by default, or 30 days for commits no branch leads to.",
        ], alt=["Reflog", "Recover commit", "Undo reset", "Undo rebase", "Recover deleted branch", "Lost commits"]),
        entry("clean", "Delete untracked files", "git clean -n", [
            "-n only lists what would be deleted. When you're sure:",
            block("git clean -fd"),
            "Warning: deletes untracked files (-f) and folders (-d) for good. Ignored files stay unless you add -x.",
        ], alt=["Clean", "git clean", "Remove untracked files", "Delete new files"], tags=[DISCARDS]),
    ]},
    {"id": "stashing", "title": "Stashing", "entries": [
        entry("stash", "Put changes aside for later", "git stash", [
            "Saves your uncommitted changes, staged and not, and puts your files back as they were at the last "
            "commit. Then you can switch branch or pull, and bring the changes back later.",
            "Untracked (new) files aren't included: see the next entry.",
        ], alt=["Stash", "Shelve", "Save for later", "git stash"]),
        entry("stash-untracked", "Put changes aside, new files too", "git stash -u", [
            "-u (--include-untracked) also stashes new files. Ignored files stay unless you use -a (--all).",
        ], alt=["Include untracked", "git stash -u", "Stash new files"]),
        entry("stash-message", "Put changes aside with a name", 'git stash push -m "<message>"', [
            block('git stash push -m "<message>"'),
            "Makes the stash easy to find in the list. Without a name, it's called \"WIP on\" the branch.",
        ], alt=["Name a stash", "git stash push -m", "Stash message"]),
        entry("stash-list", "List what's stashed", "git stash list", [
            "Newest first, as stash@{0}, stash@{1} and so on.",
            block("git stash show -p stash@{1}"),
            "Shows what one stash changes.",
        ], alt=["Stash list", "Show stash", "git stash list", "git stash show"]),
        entry("stash-pop", "Bring back the latest stash, and remove it", "git stash pop", [
            "Applies the stash to your files, then drops it from the list. If there's a conflict, it stays in the "
            "list: fix the conflict, then git stash drop.",
            "Name another with git stash pop stash@{2}.",
        ], alt=["Pop", "Unstash", "git stash pop", "Restore stash"]),
        entry("stash-apply", "Bring back a stash, and keep it", "git stash apply", [
            "Like pop, but the stash stays in the list, so you can apply it elsewhere too. Name one with git stash "
            "apply stash@{2}.",
        ], alt=["Apply", "git stash apply"]),
        entry("stash-drop", "Delete a stash", "git stash drop stash@{1}", [
            "With no name, drops the latest.",
            block("git stash clear"),
            "Warning: deletes every stash, and they may be impossible to get back.",
        ], alt=["Drop", "Clear stash", "git stash drop", "git stash clear"], tags=[DISCARDS]),
        entry("stash-branch", "Turn a stash into a branch", "git stash branch <branch>", [
            "Makes a new branch from the commit you stashed on, applies the latest stash there, and drops it if that "
            "works. Useful when the stash no longer applies cleanly where you are.",
        ], alt=["git stash branch", "Stash to branch"]),
    ]},
    {"id": "remotes-tags", "title": "Remotes and tags", "entries": [
        entry("list-remotes", "List remotes", "git remote -v", [
            "Each remote's name and URL, for fetching and pushing.",
        ], alt=["Remotes", "git remote", "Remote URL", "Where does this push"]),
        entry("add-remote", "Connect a repository to a remote", "git remote add origin <url>", [
            block("git remote add origin <url>", "git push -u origin HEAD"),
            "For a repository you made with git init: create an empty one on GitHub or the like, add it as origin, "
            "then push.",
        ], alt=["Add remote", "git remote add", "Connect to GitHub", "Publish repository"]),
        entry("set-url", "Change a remote's URL", "git remote set-url origin <url>", [
            block("git remote set-url origin <url>"),
            "When a repository moves or is renamed, or to change from HTTPS to SSH, such as git@github.com:<user>/<repo>.git.",
        ], alt=["Change remote", "git remote set-url", "HTTPS to SSH", "Moved repository"]),
        entry("rename-remote", "Rename or remove a remote", "git remote rename <old> <new>", [
            block("git remote rename <old> <new>"),
            block("git remote remove <name>"),
            "Removing a remote only forgets it here. Nothing on the server changes.",
        ], alt=["git remote rename", "git remote remove", "git remote rm"]),
        entry("push-new-branch", "Push a new branch for the first time", "git push -u origin <branch>", [
            block("git push -u origin <branch>"),
            "Creates the branch on the remote, and -u (--set-upstream) makes it the branch's upstream, so from then "
            "on plain git push and git pull work. git push -u origin HEAD does the same for the current branch.",
            block("git config --global push.autoSetupRemote true"),
            "Makes a plain git push do this for new branches.",
        ], alt=["Set upstream", "git push -u", "--set-upstream", "No upstream branch", "First push"]),
        entry("tag", "Tag a release", 'git tag -a v1.0.0 -m "<message>"', [
            block('git tag -a v1.0.0 -m "<message>"'),
            "An annotated tag: a permanent name for the current commit, with your name, the date and a message. "
            "Add a commit to tag an earlier one:",
            block('git tag -a v1.0.0 <commit> -m "<message>"'),
            block("git tag v1.0.0"),
            "A lightweight tag: just the name. Fine for your own bookmarks. Use annotated tags for releases.",
        ], alt=["Tag", "git tag", "Release", "Version", "Annotated tag"]),
        entry("list-tags", "List tags", "git tag", [
            block('git tag -l "v1.*"'),
            "Only tags that match a pattern.",
        ], alt=["Tags", "git tag -l", "Versions"]),
        entry("push-tags", "Push tags", "git push origin v1.0.0", [
            "Tags aren't pushed by git push on its own. This pushes one.",
            block("git push --follow-tags"),
            "Pushes your commits, and any annotated tags on them that the remote doesn't have.",
            block("git push --tags"),
            "Pushes every tag, including lightweight ones you may not want to share.",
        ], alt=["git push --tags", "--follow-tags", "Publish release"]),
        entry("delete-tag", "Delete a tag", "git tag -d v1.0.0", [
            "Deletes it here.",
            block("git push origin --delete v1.0.0"),
            "Deletes it on the remote. Avoid moving or deleting a tag others may have used.",
        ], alt=["Delete tag", "Remove tag", "git tag -d"]),
    ]},
    {"id": "good-habits", "title": "Good habits", "entries": [
        entry("gitignore", "Keep files out of Git", [{"text": "List them in a file called .gitignore"}], [
            "Put .gitignore in the repository's top folder, and commit it. Each line is a pattern for files Git "
            "should leave untracked, such as build output, logs, dependencies and secrets. For example:",
            block("node_modules/", "*.log", "!keep.log", ".env", "build/", title=".gitignore", language="gitignore"),
            "A / at the end matches folders only. * matches anything. ! makes an exception. A line starting # is a comment.",
            "GitHub's github/gitignore repository has ready-made files for most languages.",
        ], alt=[".gitignore", "Ignore files", "gitignore", "Exclude"]),
        entry("untrack", "Stop tracking a file, but keep it", "git rm --cached <file>", [
            ".gitignore only affects untracked files. For one that's already committed, add it to .gitignore, run "
            "this, then commit. The file stays on your computer, but leaves the repository from then on.",
            "It's still in the earlier commits. If it's a secret, see Never commit secrets.",
        ], alt=["Untrack", "git rm --cached", "Already committed", "gitignore not working"]),
        entry("check-ignore", "Why is a file ignored?", "git check-ignore -v <file>", [
            "Shows which .gitignore file and line matches it. No output means it isn't ignored.",
        ], alt=["git check-ignore", "Ignored file", "Debug gitignore"]),
        entry("secrets", "Never commit secrets", [{"text": "Keep passwords, keys and tokens out of the repository"}], [
            "Put them in a file such as .env, listed in .gitignore, or in your system's secret store.",
            "If one is committed, deleting it in a new commit isn't enough: it's still in the history, and if it was "
            "pushed, treat it as public. Change or revoke it first, straight away. Once it no longer works, it "
            "usually needn't be removed from the history. Removing it takes a tool such as git filter-repo, and rewrites "
            "history for everyone.",
            "GitHub's secret scanning, and tools such as gitleaks, can catch secrets before they're pushed.",
        ], alt=["Secrets", "Passwords", "API keys", "Tokens", ".env", "Leaked secret", "Credentials"]),
        entry("force-push", "Don't force-push a shared branch", "git push --force-with-lease", [
            "Warning: git push --force replaces the remote's branch with yours, and deletes any commits other people "
            "pushed meanwhile. Only force-push your own branch, such as after a rebase or amend.",
            block("git push --force-with-lease"),
            "--force-with-lease is the safer choice: it refuses if the remote has commits you haven't fetched. "
            "Adding --force-if-includes also catches commits fetched in the background but never looked at.",
            block("git push --force-with-lease --force-if-includes"),
            "Never force-push main.",
        ], alt=["Force push", "git push --force", "git push -f", "--force-with-lease", "--force-if-includes", "Overwrite remote"],
            tags=[REWRITES]),
        entry("commit-message", "Write a good commit message", [{"text": "A short summary line, a blank line, then why"}], [
            "Keep the first line to about 50 characters, saying what the commit does, such as \"Fix crash when the "
            "list is empty\". It's what git log --oneline and most websites show.",
            "Below a blank line, explain why the change was needed, if it isn't obvious.",
        ], alt=["Commit message", "Message style", "Good commits"]),
        entry("small-commits", "Commit little and often", [{"text": "One change per commit"}], [
            "Small commits are easier to review, to understand later, and to revert. Use git add -p to split mixed changes.",
            "Work on a branch, not main, and pull often, so you have fewer conflicts.",
        ], alt=["Best practice", "Atomic commits", "Workflow"]),
    ]},
]


def sheet_id():
    """The sheet's own ID, which never changes: kept from the file, or a new one if there's no file yet."""
    path = os.path.join(SHEET_DIR, "sheet.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            kept = json.load(f).get("id")
        if kept:
            return kept
    return str(uuid.uuid4())


sheet = {
    "schemaVersion": 1,
    "id": sheet_id(),
    "title": "Git",
    "description": "Git commands for every day: setting up, staging and committing, branches, merging and rebasing, "
                   "history, undoing mistakes, stashing, remotes and tags, with the ones that can lose work marked, "
                   "and good habits.",
    "tags": ["version control", "github", "programming", "developer", "command line", "source control", "coding"],
    "images": [
        {"id": "places", "svg": drawings.places(),
         "description": "Your files, the staging area, your repository and the remote, with arrows between them",
         "size": IMAGE_SIZE, "position": IMAGE_POSITION},
        {"id": "merge", "svg": drawings.merge(),
         "description": "Two branches with new commits joined by a merge commit",
         "size": IMAGE_SIZE, "position": IMAGE_POSITION},
        {"id": "fast-forward", "svg": drawings.fast_forward(),
         "description": "main moves forward to the tip of a branch, with no merge commit",
         "size": IMAGE_SIZE, "position": IMAGE_POSITION},
        {"id": "rebase", "svg": drawings.rebase(),
         "description": "A branch's commits copied onto the end of main, leaving the originals behind",
         "size": IMAGE_SIZE, "position": IMAGE_POSITION},
    ],
    "sections": SECTIONS,
}

# What people see before they add the sheet. CONTRIBUTING.md says how to choose them.
PREVIEW = [
    "branch-concept", "set-name", "clone", "add-part", "commit", "push", "create-switch", "merge", "rebase",
    "conflict", "log-graph", "blame", "reset-soft", "revert", "reflog", "stash", "stash-pop",
    "push-new-branch", "tag", "gitignore",
]

ABOUT = {"group": "Computing", "licence": "CC-BY-4.0", "credits": [], "preview": PREVIEW}

if __name__ == "__main__":
    os.makedirs(SHEET_DIR, exist_ok=True)
    for name, data in [("sheet.json", sheet), ("about.json", ABOUT)]:
        path = os.path.join(SHEET_DIR, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("wrote", os.path.normpath(path))
    n = sum(len(s["entries"]) for s in SECTIONS)
    print(f"{n} entries in {len(SECTIONS)} sections")
