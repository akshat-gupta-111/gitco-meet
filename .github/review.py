"""Review source as data. Never import, check out or execute the student's code."""
import ast
import base64
import json
import os
import re
from urllib.request import Request, urlopen
from urllib.error import HTTPError

# Replaced when each practice repo is created.
CONFIG = {'file': 'events.py', 'id': 'meet', 'hint': 'In the list comprehension, select the title first and put the cancellation check after the loop.', 'mate': 'Maya', 'extra': 'self.assertEqual(events[0], "Python Lab")', 'test': 'Check that the first item is the public title, Python Lab.', 'answer': '"""A small Django app for local practice. No database is required."""\nfrom django.http import JsonResponse\nfrom django.urls import path\n\nSECRET_KEY = "local-practice-only"\nROOT_URLCONF = "events"\nALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]\nEVENTS = [\n    {"id": 1, "title": "Python Lab", "cancelled": False},\n    {"id": 2, "title": "Code Picnic", "cancelled": True},\n    {"id": 3, "title": "Git Night", "cancelled": False},\n]\n\n\ndef schedule(request):\n    items = [event["title"] for event in EVENTS if not event["cancelled"]]\n    return JsonResponse({"events": items})\n\n\nurlpatterns = [path("events/", schedule)]\n', 'tests': 'import os\nimport unittest\n\nos.environ.setdefault("DJANGO_SETTINGS_MODULE", "events")\nimport django\nfrom django.test import Client\n\ndjango.setup()\n\n\nclass ScheduleTests(unittest.TestCase):\n    def test_active_events(self):\n        events = Client().get("/events/").json()["events"]\n        self.assertEqual(len(events), 2)\n        self.assertIn("Git Night", events)\n        # Add a regression check here.\n        self.assertEqual(events[0], "Python Lab")\n'}


def api(path, data=None, method=None):
    endpoint = 'https://api.github.com/repos/' + os.environ['GITHUB_REPOSITORY'] + '/'
    req = Request(endpoint + path, method=method, data=json.dumps(data).encode() if data else None,
                  headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Content-Type': 'application/json'})
    with urlopen(req, timeout=15) as result:
        return json.load(result)


def source(sha):
    if not re.fullmatch('[a-f0-9]{40}', sha):
        raise ValueError
    blob = api('git/blobs/' + sha)
    if blob['size'] > 8192:
        raise ValueError
    return base64.b64decode(blob['content']).decode('utf8')


def matches(raw, expected):
    try:
        return ast.dump(ast.parse(raw)) == ast.dump(ast.parse(expected))
    except (ValueError, SyntaxError, RecursionError):
        return False


def feedback(pr, files, commits):
    if not any(len(c['parents']) == 2 and c['parents'][1]['sha'] == pr['base']['sha'] for c in commits):
        return 'I need the team update in this branch. Start from starter, commit your fix, then merge upstream/main. Keep the merge commit.'
    if pr['changed_files'] > 2 or any(f['status'] != 'modified' or f['filename'] not in (CONFIG['file'], 'test_project.py') for f in files):
        return 'Keep this PR focused. Only edit ' + CONFIG['file'] + ' and test_project.py.'
    found = {f['filename']: f['sha'] for f in files}
    if CONFIG['file'] not in found or not matches(source(found[CONFIG['file']]), CONFIG['answer']):
        return 'Please keep both edits. ' + CONFIG['hint'] + ' Run python -m unittest. The practice checker expects the form in the README hint.'
    if 'test_project.py' not in found or not matches(source(found['test_project.py']), CONFIG['tests']):
        return 'The fix looks good. Please add one more test so this bug stays fixed. ' + CONFIG['test'] + '\n\nAdd this line inside the existing test at the comment.\n\n```python\n' + CONFIG['extra'] + '\n```\n\nRun python -m unittest, commit, push and post your review command again.'
    if pr['draft'] or len(pr['title'].strip()) < 10 or not all(x in (pr['body'] or '') for x in ['Refs #1', 'unittest']):
        return 'Mark the PR ready. Use a descriptive title of 10 characters or more. Include Refs #1 and your unittest command in the description.'
    return ''


def main():
    with open(os.environ['GITHUB_EVENT_PATH']) as f:
        event = json.load(f)
    match = re.fullmatch(r'/gitco ([a-f0-9]{32})', event['comment']['body'].strip())
    if not match:
        return
    number = event['issue']['number']
    path = 'pulls/' + str(number)
    pr = api(path)
    if pr['state'] != 'open' or pr['base']['ref'] != 'main' or pr['user']['id'] != event['comment']['user']['id']:
        return
    sha = pr['head']['sha']
    try:
        message = feedback(pr, api(path + '/files'), api(path + '/commits?per_page=100'))
    except (ValueError, UnicodeError, HTTPError):
        message = 'I could not read this change. Check the file sizes and try again.'
    if api(path)['head']['sha'] != sha:
        return
    body = {'project': CONFIG['id'], 'ticket': match[1], 'number': number,
            'sha': sha, 'login': pr['user']['login'], 'githubId': pr['user']['id'],
            'status': 'changes' if message else 'accepted', 'feedback': message}
    req = Request('https://gitco.vercel.app/api/journey', data=json.dumps(body).encode(),
                  headers={'Authorization': 'Bearer ' + os.environ['HOOK'], 'Content-Type': 'application/json'})
    with urlopen(req, timeout=15) as result:
        if not json.load(result).get('linked'):
            message = 'Open the project in Gitco. Check the account name and copy the review command again.'
    review = {'commit_id': sha, 'event': 'REQUEST_CHANGES' if message else 'COMMENT',
              'body': '**' + CONFIG['mate'] + ' · simulated review**\n\n' + (message or 'Practice accepted! You kept both changes and added the regression check. Closing without merging so everyone can practice.')}
    try:
        api(path + '/reviews', review)
    except HTTPError as exc:
        if exc.code not in (403, 422):
            raise
        api('issues/' + str(number) + '/comments', {'body': ('Changes requested. ' if message else '') + review['body']})
    if not message and api(path)['head']['sha'] == sha:
        api(path, {'state': 'closed'}, method='PATCH')


if __name__ == '__main__':
    main()
