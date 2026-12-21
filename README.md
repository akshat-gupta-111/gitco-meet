# Campus Meet

A Django project for [Gitco](https://gitco.akshatcodes.me). This repo is for practice. GitHub issues, comments and pull requests here are public.

## Issue #1

The GET /events/ view lists cancelled workshops. Return only active workshops in the JSON list. Hide cancelled workshops from the events page.

1. Fork this project and clone your fork. Open the folder. Use Python 3.11 or newer and Git. The starter branch comes from the original repo.
2. Set up a virtual environment. On Windows, use `.venv\Scripts\Activate.ps1` in PowerShell instead of the source line.

```sh
git remote add upstream https://github.com/akshat-gupta-111/gitco-meet.git
git fetch upstream
git switch -c fix-meet upstream/starter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
```

3. The first test should fail. Edit `events.py`. Run the tests again, then save the fix.

```sh
git add events.py
git commit -m "Fix issue one"
git merge upstream/main
```

4. Git should stop with a conflict. Maya changed the same line. Their update says “I switched the public list from internal IDs to titles. Keep titles in the response when you filter out cancellations.” Remove the conflict markers and keep both changes. If you need to start this merge again, use `git merge --abort` before redoing it. Avoid rebasing or squashing for this exercise.

```sh
python -m unittest
git add events.py
git commit -m "Combine both changes"
git push -u origin fix-meet
```

5. Open a pull request against the original main branch. Use a clear title and include `Refs #1` and `python -m unittest` in your description. Copy your public review comment from Projects in Gitco. Post it as a separate PR comment. Never post your sign-in key.
6. Read the review. Update test_project.py, run the tests, commit, push and post the same command again. The bot compares Python structure without running your code. It closes accepted PRs without merging. The starter branch stays available for everyone.

Try the app locally with `python -m django runserver --settings=events --noreload`.

<details><summary>Stuck? See the exact form for this exercise.</summary>

Before merging, change `items = [event["id"] for event in EVENTS]` to `items = [event["id"] for event in EVENTS if not event["cancelled"]]`.

After merging, use `items = [event["title"] for event in EVENTS if not event["cancelled"]]`. Other valid solutions may fall outside this practice checker.
</details>
