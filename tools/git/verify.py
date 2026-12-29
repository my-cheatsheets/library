"""Runs the Git sheet's commands in throwaway repositories, and checks each does what the sheet says.

Run: python3 tools/git/verify.py

Everything happens in a temporary folder, with HOME pointed there too, so --global settings
never touch your own. A bare repository in the same folder stands in for the remote.
The last check is that every command in the sheet's answers and code blocks was run.
Prints one line per check, and exits with 1 if any fails.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TMP = tempfile.mkdtemp(prefix="git-sheet-")
ENV = dict(os.environ, HOME=TMP, XDG_CONFIG_HOME=os.path.join(TMP, ".config"), GIT_CONFIG_NOSYSTEM="1",
           GIT_TERMINAL_PROMPT="0", GIT_EDITOR="true", GIT_PAGER="cat", PAGER="cat", LC_ALL="C")
SHEET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sheets", "git", "sheet.json")
failures = 0
ran = set()                                                 # every command run, for all_run

# In the sheet, but not run: opens a manual page.
NOT_RUN = {"git help <command>"}


def run(cmd, cwd, ok=True, stdin=None):
    """Runs a shell command. Returns its output. With ok=False, the command is expected to fail."""
    ran.update(cmd.split(" && "))
    p = subprocess.run(cmd, cwd=cwd, env=ENV, shell=True, input=stdin, capture_output=True, text=True)
    if ok and p.returncode != 0:
        raise AssertionError(f"{cmd!r} failed: {p.stderr.strip() or p.stdout.strip()}")
    if not ok and p.returncode == 0:
        raise AssertionError(f"{cmd!r} should have failed")
    return p.stdout + p.stderr


def check(name, fn):
    global failures
    try:
        fn()
        print(f"ok    {name}")
    except AssertionError as e:
        failures += 1
        print(f"FAIL  {name}: {e}")


def write(repo, path, text):
    full = os.path.join(repo, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(text)


def read(repo, path):
    with open(os.path.join(repo, path)) as f:
        return f.read()


def exists(repo, path):
    return os.path.exists(os.path.join(repo, path))


def head(repo, ref="HEAD"):
    return run(f"git rev-parse {ref}", repo).strip()


def count(repo, ref="HEAD"):
    return int(run(f"git rev-list --count {ref}", repo))


# A fresh repository with one commit, pushed to a bare "remote", for each check that needs one.
def fresh(name):
    remote = os.path.join(TMP, name + ".git")
    repo = os.path.join(TMP, name)
    run(f"git init --bare -b main {remote}", TMP)
    run(f"git clone {remote} {repo}", TMP)
    run("git switch -c main", repo)
    write(repo, "a.txt", "one\n")
    run("git add a.txt && git commit -m 'First'", repo)
    run("git push -u origin main", repo)
    return repo, remote


def setting_up():
    run('git config --global user.name "Ada Lovelace"', TMP)
    run('git config --global user.email "ada@example.com"', TMP)
    assert run("git config --global user.name", TMP).strip() == "Ada Lovelace"
    run("git config --global init.defaultBranch main", TMP)
    run("git init newrepo", TMP)
    assert run("git symbolic-ref --short HEAD", os.path.join(TMP, "newrepo")).strip() == "main"
    out = run("git config --list --show-origin", TMP)
    assert ".gitconfig" in out and "user.email=ada@example.com" in out
    run('git config --global core.editor "code --wait"', TMP)
    run('git config --global core.editor "nano"', TMP)
    run("git config --global pull.rebase false", TMP)


def init_and_clone():
    os.makedirs(os.path.join(TMP, "plain"))
    run("git init", os.path.join(TMP, "plain"))
    assert exists(TMP, "plain/.git")
    repo, remote = fresh("clone-src")
    run(f"git clone {remote}", os.path.join(TMP, "plain"))
    assert exists(TMP, "plain/clone-src/a.txt")
    run(f"git clone {remote} myfolder", TMP)
    assert exists(TMP, "myfolder/a.txt")
    assert "origin" in run("git remote -v", os.path.join(TMP, "myfolder"))


def help_works():
    assert "usage: git commit" in run("git commit -h", TMP, ok=False)


def name_a_commit():
    repo, _ = fresh("names")
    for i in range(3):
        write(repo, "a.txt", f"{i}\n")
        run(f"git commit -am 'c{i}'", repo)
    assert head(repo, "HEAD~1") == head(repo, "HEAD^")
    short = run("git log --oneline -n 1", repo).split()[0]
    assert head(repo, short) == head(repo)
    assert count(repo, "HEAD~3") == 1


def everyday():
    repo, remote = fresh("everyday")
    write(repo, "a.txt", "two\n")
    write(repo, "new.txt", "new\n")
    out = run("git status -s", repo)
    assert " M a.txt" in out and "?? new.txt" in out
    # commit -a leaves new files alone
    run("git commit -am 'Change a'", repo)
    assert "?? new.txt" in run("git status -s", repo)
    # add -A stages new, changed and deleted files
    write(repo, "a.txt", "three\n")
    run("git rm -q --cached a.txt && git commit -qm tmp && git add a.txt && git commit -qm back", repo)  # setup only
    os.remove(os.path.join(repo, "a.txt"))
    write(repo, "sub/b.txt", "b\n")
    run("git add -A", repo)
    out = run("git status -s", repo)
    assert "D  a.txt" in out and "A  new.txt" in out and "A  sub/b.txt" in out
    run('git commit -m "Lots"', repo)
    # amend --no-edit keeps the message, adds the change, keeps the commit count
    n = count(repo)
    write(repo, "forgot.txt", "x\n")
    run("git add forgot.txt", repo)
    run("git commit --amend --no-edit", repo)
    assert count(repo) == n and "Lots" in run("git log -1 --format=%s", repo)
    assert "forgot.txt" in run("git show --stat HEAD", repo)
    run("git push", repo)
    # rm and mv stage the change
    run("git rm new.txt", repo)
    run("git mv forgot.txt remembered.txt", repo)
    out = run("git status -s", repo)
    assert "D  new.txt" in out and "R  forgot.txt -> remembered.txt" in out


def add_patch():
    repo, _ = fresh("patch")
    write(repo, "a.txt", "".join(f"line {i}\n" for i in range(30)))
    run("git commit -qam base", repo)
    lines = [f"line {i}\n" for i in range(30)]
    lines[0] = "CHANGED 0\n"
    lines[29] = "CHANGED 29\n"
    write(repo, "a.txt", "".join(lines))
    # y to the first hunk, n to the second
    run("git add -p", repo, stdin="y\nn\n")
    staged = run("git diff --staged", repo)
    assert "CHANGED 0" in staged and "CHANGED 29" not in staged
    assert "CHANGED 29" in run("git diff", repo)


def push_pull_fetch():
    repo, remote = fresh("sync")
    other = os.path.join(TMP, "sync-other")
    run(f"git clone {remote} {other}", TMP)
    write(other, "o.txt", "o\n")
    run("git add o.txt && git commit -m other && git push", other)
    # fetch doesn't touch your files or branch
    before = head(repo)
    run("git fetch", repo)
    assert head(repo) == before and not exists(repo, "o.txt")
    assert "other" in run("git log --oneline main..origin/main", repo)
    # push is refused when the remote has commits you don't
    write(repo, "mine.txt", "m\n")
    run("git add mine.txt && git commit -m mine", repo)
    out = run("git push", repo, ok=False)
    assert "rejected" in out
    # pull with pull.rebase false merges
    run("git pull", repo)
    assert exists(repo, "o.txt") and len(run("git log -1 --format=%P", repo).split()) == 2
    run("git push", repo)
    # pull --rebase keeps a straight line
    write(other, "o2.txt", "o\n")
    run("git add o2.txt && git commit -m other2 && git pull --no-rebase && git push", other)
    write(repo, "m2.txt", "m\n")
    run("git add m2.txt && git commit -m mine2", repo)
    run("git pull --rebase", repo)
    assert len(run("git log -1 --format=%P", repo).split()) == 1 and exists(repo, "o2.txt")


def divergent_default():
    # With no pull setting, recent Git stops and asks you to choose.
    repo, remote = fresh("diverge")
    other = os.path.join(TMP, "diverge-other")
    run(f"git clone {remote} {other}", TMP)
    run("git commit --allow-empty -m other && git push", other)
    run("git commit --allow-empty -m mine", repo)
    run("git config --global --unset pull.rebase", TMP)
    try:
        out = run("git pull", repo, ok=False)
        assert "divergent branches" in out, out
    finally:
        run("git config --global pull.rebase false", TMP)
    # pull stops, changing nothing, if a file you've changed would be overwritten
    write(other, "a.txt", "theirs\n")
    run("git commit -am theirs && git push", other)
    write(repo, "a.txt", "mine, uncommitted\n")
    before = head(repo)
    out = run("git pull --rebase", repo, ok=False)
    assert "unstaged changes" in out, out
    out = run("git pull --no-rebase", repo, ok=False)
    assert "would be overwritten" in out, out
    assert head(repo) == before and read(repo, "a.txt") == "mine, uncommitted\n"
    run("git restore a.txt", repo)
    run("git config --global pull.ff only", TMP)
    try:
        out = run("git pull", repo, ok=False)
    finally:
        run("git config --global --unset pull.ff", TMP)
    assert "Not possible to fast-forward" in out or "fast-forward" in out, out


def prune():
    repo, remote = fresh("prune")
    run("git push origin main:gone", repo)
    run("git fetch", repo)
    assert "origin/gone" in run("git branch -a", repo)
    run(f"git --git-dir={remote} branch -D gone", TMP)
    run("git fetch --prune", repo)
    assert "origin/gone" not in run("git branch -a", repo)


def branches():
    repo, remote = fresh("branches")
    assert "* main" in run("git branch", repo)
    write(repo, "wip.txt", "wip\n")
    run("git switch -c feature", repo)
    assert exists(repo, "wip.txt")                      # uncommitted changes come along
    assert "* feature" in run("git branch", repo)
    run("git switch main", repo)
    run("git switch -", repo)
    assert run("git branch --show-current", repo).strip() == "feature"
    run("git switch -", repo)
    run("git checkout -b old-style", repo)               # older form
    run("git checkout main", repo)
    run("git switch -c hotfix main", repo)
    run("git switch main", repo)
    run("git branch bookmark", repo)
    assert run("git branch --show-current", repo).strip() == "main"
    assert "upstream" not in run("git branch -vv", repo) and "[origin/main]" in run("git branch -vv", repo)
    # rename current and another
    run("git switch feature", repo)
    run("git branch -m feature2", repo)
    run("git branch -m bookmark mark", repo)
    out = run("git branch", repo)
    assert "feature2" in out and "mark" in out and "bookmark" not in out
    # rename on the remote
    run("git push -u origin feature2", repo)
    run("git branch -m feature2 feature3", repo)
    run("git push -u origin feature3", repo)
    run("git push origin --delete feature2", repo)
    remote_branches = run(f"git --git-dir={remote} branch", TMP)
    assert "feature3" in remote_branches and "feature2" not in remote_branches
    # -d refuses unmerged, -D forces
    run("git add wip.txt && git commit -m wip", repo)
    run("git switch main", repo)
    assert "not fully merged" in run("git branch -d feature3", repo, ok=False)
    run("git branch -D feature3", repo)
    assert "cannot delete" in run("git branch -d main", repo, ok=False).lower()
    run("git branch -d mark", repo)
    # switching to a branch only the remote has makes a tracking branch
    run("git switch feature3", repo)
    assert "[origin/feature3]" in run("git branch -vv", repo)
    run("git switch main", repo)
    run("git push origin --delete feature3", repo)


def switch_refuses():
    repo, _ = fresh("refuse")
    run("git switch -c other", repo)
    write(repo, "a.txt", "other\n")
    run("git commit -am other", repo)
    run("git switch main", repo)
    write(repo, "a.txt", "local change\n")
    out = run("git switch other", repo, ok=False)
    assert "would be overwritten" in out


def merging():
    repo, _ = fresh("merge")
    # fast-forward
    run("git switch -c feat", repo)
    write(repo, "f.txt", "f\n")
    run("git add f.txt && git commit -m f1", repo)
    run("git switch main", repo)
    run("git merge feat", repo)
    assert head(repo) == head(repo, "feat") and len(run("git log -1 --format=%P", repo).split()) == 1
    # --no-ff makes a merge commit
    run("git switch feat", repo)
    run("git commit --allow-empty -m f2", repo)
    run("git switch main", repo)
    run("git merge --no-ff feat", repo)
    assert len(run("git log -1 --format=%P", repo).split()) == 2
    # --ff-only refuses when it can't fast-forward
    run("git switch feat", repo)
    run("git commit --allow-empty -m f3", repo)
    run("git switch main", repo)
    run("git commit --allow-empty -m m1", repo)
    run("git merge --ff-only feat", repo, ok=False)
    # both have new commits: a merge commit
    run("git merge feat", repo)
    assert len(run("git log -1 --format=%P", repo).split()) == 2


def conflicts():
    repo, _ = fresh("conflict")
    run("git switch -c theirs", repo)
    write(repo, "a.txt", "theirs\n")
    run("git commit -am theirs", repo)
    run("git switch main", repo)
    write(repo, "a.txt", "ours\n")
    run("git commit -am ours", repo)
    run("git merge theirs", repo, ok=False)
    assert "both modified:   a.txt" in run("git status", repo)
    text = read(repo, "a.txt")
    assert text.startswith("<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> theirs")
    # abort puts it back
    run("git merge --abort", repo)
    assert read(repo, "a.txt") == "ours\n"
    # resolve: edit, add, commit
    run("git merge theirs", repo, ok=False)
    write(repo, "a.txt", "both\n")
    run("git add a.txt", repo)
    run("git commit", repo)                                # GIT_EDITOR=true keeps the default message
    assert len(run("git log -1 --format=%P", repo).split()) == 2
    # in a rebase: add, then rebase --continue; and --abort
    run("git switch -c r1 HEAD~1", repo)
    write(repo, "a.txt", "r1\n")
    run("git commit -am r1", repo)
    run("git rebase main", repo, ok=False)
    run("git rebase --abort", repo)
    assert read(repo, "a.txt") == "r1\n"
    run("git rebase main", repo, ok=False)
    write(repo, "a.txt", "fixed\n")
    run("git add a.txt", repo)
    run("git rebase --continue", repo)
    assert read(repo, "a.txt") == "fixed\n"


def rebasing():
    repo, _ = fresh("rebase")
    run("git switch -c feat", repo)
    write(repo, "f1.txt", "1\n")
    run("git add f1.txt && git commit -m f1", repo)
    write(repo, "f2.txt", "2\n")
    run("git add f2.txt && git commit -m f2", repo)
    old = head(repo)
    run("git switch main && git commit --allow-empty -m m1 && git switch feat", repo)
    run("git rebase main", repo)
    assert head(repo) != old                                # new commits
    assert head(repo, "HEAD~2") == head(repo, "main")       # on top of main
    assert run("git log --format=%s -2", repo).split() == ["f2", "f1"]
    # cherry-pick
    run("git switch main", repo)
    run("git cherry-pick feat~1", repo)
    assert run("git log -1 --format=%s", repo).strip() == "f1"


def detached():
    repo, _ = fresh("detach")
    write(repo, "a.txt", "two\n")
    run("git commit -am two", repo)
    run("git switch --detach HEAD~1", repo)
    assert read(repo, "a.txt") == "one\n" and run("git branch --show-current", repo).strip() == ""
    run("git switch -", repo)
    assert run("git branch --show-current", repo).strip() == "main"
    run("git checkout HEAD~1", repo)                       # older form
    assert "HEAD detached" in run("git status", repo)
    run("git switch main", repo)


def history():
    repo, _ = fresh("history")
    write(repo, "a.txt", "needle\n")
    run("git commit -am 'Add the needle'", repo)
    write(repo, "a.txt", "gone\n")
    run("git commit -am 'Remove it'", repo)
    run("git mv a.txt b.txt && git commit -m 'Rename'", repo)
    assert "Add the needle" in run("git log", repo)
    assert "+needle" in run("git log -p", repo)
    assert len(run("git log --oneline", repo).splitlines()) == 4
    assert len(run("git log --oneline -n 2", repo).splitlines()) == 2
    assert "*" in run("git log --oneline --graph --all", repo)
    follow = run("git log --follow -p -- b.txt", repo)
    assert "First" in follow and "needle" in follow
    assert "Add the needle" in run('git log --grep="needle"', repo)
    assert "Add the needle" in run('git log -i --grep="NEEDLE"', repo)
    out = run('git log -S "needle"', repo)
    assert "Remove it" in out and "Add the needle" in out and "Rename" not in out
    pick = run('git log -S "needle" --format=%s', repo).split("\n")
    assert pick[:2] == ["Remove it", "Add the needle"], pick
    write(repo, "b.txt", "unstaged\n")
    assert "+unstaged" in run("git diff", repo) and run("git diff --staged", repo) == ""
    run("git add b.txt", repo)
    assert "+unstaged" in run("git diff --staged", repo) and run("git diff --cached", repo) == run("git diff --staged", repo)
    assert run("git diff", repo) == "" and "+unstaged" in run("git diff HEAD", repo)
    run("git commit -m staged", repo)
    assert "gone" in run("git show HEAD~1:b.txt", repo)
    assert "b.txt" in run("git show --stat", repo)
    blame = run("git blame b.txt", repo)
    assert "Ada Lovelace" in blame
    write(repo, "c.txt", "".join(f"{i}\n" for i in range(1, 31)))
    run("git add c.txt && git commit -m c", repo)
    assert len(run("git blame -L 10,20 c.txt", repo).splitlines()) == 11


def diff_dots():
    repo, _ = fresh("dots")
    run("git switch -c feat", repo)
    write(repo, "feat.txt", "f\n")
    run("git add feat.txt && git commit -m feat", repo)
    run("git switch main", repo)
    write(repo, "main.txt", "m\n")
    run("git add main.txt && git commit -m main", repo)
    two = run("git diff --stat main..feat", repo)
    three = run("git diff --stat main...feat", repo)
    assert "main.txt" in two and "feat.txt" in two          # both sides' differences
    assert "feat.txt" in three and "main.txt" not in three  # only the branch's own changes
    out = run("git diff main..feat", repo)
    assert "main.txt" in out and "feat.txt" in out
    out = run("git log main..feat", repo)
    assert out.count("commit ") == 1 and "feat" in out      # only the branch's own commit


def undoing():
    repo, remote = fresh("undo")
    write(repo, "a.txt", "changed\n")
    run("git restore a.txt", repo)
    assert read(repo, "a.txt") == "one\n"
    write(repo, "a.txt", "changed\n")
    run("git checkout -- a.txt", repo)
    assert read(repo, "a.txt") == "one\n"
    # restore . keeps staged changes and new files
    write(repo, "b.txt", "b\n")
    run("git add b.txt && git commit -m b", repo)
    write(repo, "a.txt", "staged\n")
    run("git add a.txt", repo)
    write(repo, "b.txt", "unstaged\n")
    write(repo, "new.txt", "new\n")
    run("git restore .", repo)
    assert read(repo, "b.txt") == "b\n" and read(repo, "a.txt") == "staged\n" and exists(repo, "new.txt")
    # unstage keeps the change
    run("git restore --staged a.txt", repo)
    assert run("git diff --staged", repo) == "" and read(repo, "a.txt") == "staged\n"
    run("git add a.txt", repo)
    run("git reset HEAD a.txt", repo)
    assert run("git diff --staged", repo) == "" and read(repo, "a.txt") == "staged\n"
    # amend the message
    run("git commit -am 'Tpyo'", repo)
    run('git commit --amend -m "Typo"', repo)
    assert run("git log -1 --format=%s", repo).strip() == "Typo"
    # reset --soft keeps changes staged
    n = count(repo)
    run("git reset --soft HEAD~1", repo)
    assert count(repo) == n - 1 and "+staged" in run("git diff --staged", repo)
    run("git commit -m again", repo)
    # reset (mixed) keeps changes unstaged
    run("git reset HEAD~1", repo)
    assert count(repo) == n - 1 and run("git diff --staged", repo) == "" and "+staged" in run("git diff", repo)
    run("git commit -am again", repo)
    # reset --hard HEAD~1 drops the commit and uncommitted changes
    write(repo, "b.txt", "uncommitted\n")
    run("git reset --hard HEAD~1", repo)
    assert count(repo) == n - 1 and read(repo, "a.txt") == "one\n" and read(repo, "b.txt") == "b\n"
    # reset --hard: back to the last commit, untracked files stay
    write(repo, "a.txt", "x\n")
    run("git add a.txt", repo)
    write(repo, "b.txt", "y\n")
    run("git reset --hard", repo)
    assert read(repo, "a.txt") == "one\n" and read(repo, "b.txt") == "b\n" and exists(repo, "new.txt")
    # clean: -n lists, -fd deletes, ignored files stay
    os.makedirs(os.path.join(repo, "newdir"))
    write(repo, "newdir/x.txt", "x\n")
    write(repo, ".gitignore", "*.log\n")
    write(repo, "keep.log", "log\n")
    out = run("git clean -n", repo)
    assert "Would remove new.txt" in out and exists(repo, "new.txt")
    run("git clean -fd", repo)
    assert not exists(repo, "new.txt") and not exists(repo, "newdir") and exists(repo, "keep.log")


def revert_and_restore_old():
    repo, _ = fresh("revert")
    write(repo, "a.txt", "two\n")
    run("git commit -am two", repo)
    n = count(repo)
    run("git revert HEAD", repo)
    assert count(repo) == n + 1 and read(repo, "a.txt") == "one\n"
    # revert a merge with -m 1
    run("git switch -c side", repo)
    write(repo, "side.txt", "s\n")
    run("git add side.txt && git commit -m side", repo)
    run("git switch main && git commit --allow-empty -m m && git merge --no-edit side", repo)
    run("git revert -m 1 HEAD", repo)
    assert not exists(repo, "side.txt")
    # restore a file from an earlier commit, and a deleted file
    run("git restore --source=HEAD~4 a.txt", repo)          # the "two" commit
    assert read(repo, "a.txt") == "two\n"
    run("git checkout HEAD -- a.txt", repo)
    run("git rm a.txt && git commit -m 'Delete a'", repo)
    deleting = run("git log -1 --format=%h -- a.txt", repo).strip()
    run(f"git restore --source={deleting}~1 a.txt", repo)
    assert read(repo, "a.txt") == "one\n"
    run(f"git checkout {deleting}~1 -- a.txt", repo)         # older form


def move_commit_and_reflog():
    repo, _ = fresh("move")
    run("git commit --allow-empty -m oops", repo)
    oops = head(repo)
    run("git branch rescue", repo)
    run("git reset --hard HEAD~1", repo)
    run("git switch rescue", repo)
    assert head(repo) == oops and head(repo, "main") == head(repo, "rescue~1")
    # reflog finds a commit after a reset and a deleted branch
    run("git switch main", repo)
    run("git branch -D rescue", repo)
    assert oops[:7] in run("git reflog", repo)
    run(f"git branch found {oops}", repo)
    assert head(repo, "found") == oops
    run("git commit --allow-empty -m later && git reset --hard HEAD~1", repo)
    assert "later" in run("git log -1 --format=%s HEAD@{1}", repo)


def match_remote():
    repo, _ = fresh("match")
    run("git commit --allow-empty -m local", repo)
    write(repo, "a.txt", "dirty\n")
    run("git fetch", repo)
    run("git reset --hard origin/main", repo)
    assert head(repo) == head(repo, "origin/main") and read(repo, "a.txt") == "one\n"


def stashing():
    repo, _ = fresh("stash")
    write(repo, "a.txt", "staged\n")
    run("git add a.txt", repo)
    write(repo, "new.txt", "new\n")
    run("git stash", repo)
    assert read(repo, "a.txt") == "one\n" and exists(repo, "new.txt")   # untracked stays
    assert "WIP on main" in run("git stash list", repo)
    run("git stash pop", repo)
    assert read(repo, "a.txt") == "staged\n" and run("git stash list", repo) == ""
    run("git stash -u", repo)
    assert not exists(repo, "new.txt")
    run("git stash apply", repo)
    assert exists(repo, "new.txt") and "stash@{0}" in run("git stash list", repo)
    run("git stash drop", repo)
    write(repo, "a.txt", "named\n")
    run('git stash push -m "half done"', repo)
    write(repo, "a.txt", "second\n")
    run("git stash", repo)
    out = run("git stash list", repo)
    assert "stash@{1}: On main: half done" in out, out
    assert "+named" in run("git stash show -p stash@{1}", repo)
    run("git stash apply stash@{1}", repo)
    assert read(repo, "a.txt") == "named\n"
    run("git restore a.txt", repo)
    run("git stash drop stash@{1}", repo)
    assert "half done" not in run("git stash list", repo)
    # pop with a conflict keeps the stash
    write(repo, "a.txt", "conflict\n")
    run("git commit -qam conflict", repo)
    out = run("git stash pop", repo, ok=False)
    assert "conflict" in out.lower() and "stash@{0}" in run("git stash list", repo)
    run("git reset --hard", repo)
    # stash branch: makes a branch at the stash's commit, applies it, drops it
    run("git stash branch from-stash", repo)
    assert run("git branch --show-current", repo).strip() == "from-stash"
    assert read(repo, "a.txt") == "second\n"
    run("git stash", repo)
    run("git stash clear", repo)
    assert run("git stash list", repo) == ""


def remotes_and_tags():
    repo, remote = fresh("remotes")
    assert "origin\t" in run("git remote -v", repo)
    run("git remote rename origin upstream", repo)
    run("git remote remove upstream", repo)
    assert run("git remote -v", repo) == ""
    run(f"git remote add origin {remote}", repo)
    run(f"git remote set-url origin {remote}", repo)
    run("git fetch", repo)
    run("git switch -c new-one", repo)
    run("git push -u origin new-one", repo)
    assert "[origin/new-one]" in run("git branch -vv", repo)
    run("git switch -c another", repo)
    run("git push -u origin HEAD", repo)
    assert "[origin/another]" in run("git branch -vv", repo)
    run("git config --global push.autoSetupRemote true", TMP)
    run("git switch -c auto", repo)
    run("git push", repo)
    assert "[origin/auto]" in run("git branch -vv", repo)
    # tags
    run('git tag -a v1.0.0 -m "First release"', repo)
    assert run("git cat-file -t v1.0.0", repo).strip() == "tag"
    run("git tag light", repo)
    assert run("git cat-file -t light", repo).strip() == "commit"
    run('git tag -a v0.9.0 HEAD -m "Older"', repo)
    run("git tag v1.1", repo)
    assert run('git tag -l "v1.*"', repo).split() == ["v1.0.0", "v1.1"]
    assert "v1.0.0" in run("git tag", repo)
    remote_tags = lambda: run(f"git --git-dir={remote} tag", TMP).split()
    run("git push", repo)
    assert remote_tags() == []                                 # plain push sends no tags
    run("git push origin v1.0.0", repo)
    assert remote_tags() == ["v1.0.0"]
    run("git push --follow-tags", repo)
    assert remote_tags() == ["v0.9.0", "v1.0.0"]                  # annotated only
    run("git push --tags", repo)
    assert remote_tags() == ["light", "v0.9.0", "v1.0.0", "v1.1"]
    run("git tag -d v1.1", repo)
    run("git push origin --delete v1.1", repo)
    assert "v1.1" not in remote_tags() and "v1.1" not in run("git tag", repo)


def connect_to_remote():
    # a repository made with git init, connected to an empty remote and pushed
    remote, repo = os.path.join(TMP, "empty.git"), os.path.join(TMP, "made-here")
    run(f"git init --bare -b main {remote}", TMP)
    run(f"git init {repo}", TMP)
    run("git commit --allow-empty -m First", repo)
    run(f"git remote add origin {remote}", repo)
    run("git push -u origin HEAD", repo)
    assert head(repo) == head(repo, "origin/main") and "[origin/main]" in run("git branch -vv", repo)


def force_push():
    repo, remote = fresh("force")
    other = os.path.join(TMP, "force-other")
    run(f"git clone {remote} {other}", TMP)
    run("git commit --allow-empty -m theirs && git push", other)
    run("git commit --allow-empty -m mine", repo)
    # the lease refuses: the remote has a commit we haven't fetched
    out = run("git push --force-with-lease", repo, ok=False)
    assert "stale info" in out, out
    # after a background fetch the lease alone passes, but --force-if-includes still refuses
    run("git fetch", repo)
    out = run("git push --force-with-lease --force-if-includes", repo, ok=False)
    assert "rejected" in out, out
    # once integrated (here, a rebase), it goes through
    run("git rebase origin/main", repo)
    run("git push --force-with-lease --force-if-includes", repo)


def ignoring():
    repo, _ = fresh("ignore")
    write(repo, ".gitignore", "node_modules/\n*.log\n!keep.log\n.env\nbuild/\n# a comment\n")
    write(repo, "node_modules/x.js", "x\n")
    write(repo, "debug.log", "x\n")
    write(repo, ".env", "SECRET=1\n")
    write(repo, "build/out.bin", "x\n")
    write(repo, "keep.log", "x\n")
    out = run("git status -s --untracked-files=all", repo)
    assert "?? .gitignore" in out and "node_modules" not in out and "debug.log" not in out and ".env\n" not in out
    assert "build/out.bin" not in out
    assert "?? keep.log" in out                                   # the ! exception
    out = run("git check-ignore -v debug.log", repo)
    assert ".gitignore:2:*.log" in out
    assert run("git check-ignore -v a.txt", repo, ok=False) == ""
    # stop tracking a committed file, keep it on disk
    write(repo, "secret.cfg", "x\n")
    run("git add secret.cfg && git commit -m oops", repo)
    write(repo, ".gitignore", "secret.cfg\n")
    run("git rm --cached secret.cfg", repo)
    run("git add .gitignore && git commit -m untrack", repo)
    assert exists(repo, "secret.cfg") and "secret.cfg" not in run("git ls-files", repo)
    assert "secret.cfg" in run("git show --stat HEAD~1", repo)    # still in history


def sheet_commands():
    """Every command in the sheet's answers and code blocks."""
    with open(SHEET) as f:
        sheet = json.load(f)
    for section in sheet["sections"]:
        for e in section["entries"]:
            for part in e["answer"]:
                yield from [t for t in [part.get("text", "")] + part.get("steps", []) if t.startswith("git ")]
            for part in e.get("detail", []):
                if part.get("code", {}).get("language") == "bash":  # ignoring() checks the .gitignore example
                    yield from part["code"]["text"].split("\n")


def all_run():
    """Every command in the sheet was run, with something in place of each <placeholder>, tag name and stash."""
    missing = set()
    for command in set(sheet_commands()) - NOT_RUN:
        pattern = ""
        for piece in re.split(r'("<[^>]*>"|<[^>]*>|v1\.0\.0|stash@\{1\})', command):
            if piece.startswith('"<'):
                pattern += r"""(["'])[^"']+["']"""
            elif piece.startswith("<") or piece in ("v1.0.0", "stash@{1}"):
                pattern += r"\S+"
            else:
                pattern += re.escape(piece)
        if not any(re.fullmatch(pattern, c) for c in ran):
            missing.add(command)
    assert not missing, "not run: " + "; ".join(sorted(missing))


def main():
    print(run("git --version", TMP).strip())
    for name, fn in [
        ("setting up: name, email, default branch, editor, pull, config list", setting_up),
        ("init and clone", init_and_clone),
        ("help: git <command> -h", help_works),
        ("naming commits: HEAD~1, HEAD^, short hash", name_a_commit),
        ("everyday: status, add, add -A, commit -am, amend, rm, mv", everyday),
        ("add -p stages part of a file", add_patch),
        ("push, pull, fetch, pull --rebase", push_pull_fetch),
        ("pull with no setting stops on divergent branches", divergent_default),
        ("fetch --prune", prune),
        ("branches: list, switch, -c, -, rename, delete, remote", branches),
        ("switch refuses to overwrite changes", switch_refuses),
        ("merge: fast-forward, --no-ff, --ff-only, merge commit", merging),
        ("conflicts: markers, abort, resolve, rebase --continue", conflicts),
        ("rebase and cherry-pick", rebasing),
        ("detached HEAD", detached),
        ("history: log, graph, follow, grep, -S, diff, show, blame", history),
        ("diff and log with two and three dots", diff_dots),
        ("undoing: restore, unstage, amend, reset soft/mixed/hard, clean", undoing),
        ("revert, revert -m 1, restore --source", revert_and_restore_old),
        ("move a commit to a branch, reflog", move_commit_and_reflog),
        ("match the remote", match_remote),
        ("stashing", stashing),
        ("remotes and tags", remotes_and_tags),
        ("connect a new repository to a remote", connect_to_remote),
        ("force push with lease and if-includes", force_push),
        (".gitignore, check-ignore, rm --cached", ignoring),
        ("every command in an answer or a code block was run", all_run),
    ]:
        check(name, fn)
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"{failures} failed" if failures else "All checks pass.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
