from pathlib import Path
import json
import sqlite3

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data' / 'study.sqlite3'
PAGES_STATIC = ROOT.parent / 'static' / 'discrete-math'
OUT = (PAGES_STATIC if PAGES_STATIC.is_dir() else ROOT / 'static') / 'data.json'


def build():
    chapters = [json.loads(path.read_text(encoding='utf-8')) for path in sorted((ROOT / 'content').glob('chapter*.json'))]
    DB.parent.mkdir(parents=True, exist_ok=True)
    done_by_url = {}
    if DB.exists():
        with sqlite3.connect(DB) as old:
            try:
                done_by_url = dict(old.execute('SELECT url, done FROM videos'))
            except sqlite3.Error:
                pass
    with sqlite3.connect(DB) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript('''
        CREATE TABLE IF NOT EXISTS chapters(id INTEGER PRIMARY KEY, title TEXT UNIQUE NOT NULL, summary TEXT NOT NULL, position INTEGER UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS topics(id INTEGER PRIMARY KEY, chapter_id INTEGER NOT NULL REFERENCES chapters(id) ON DELETE CASCADE, section TEXT NOT NULL, title TEXT NOT NULL, summary TEXT NOT NULL, position INTEGER NOT NULL, UNIQUE(chapter_id,section));
        CREATE TABLE IF NOT EXISTS videos(id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE, url TEXT NOT NULL UNIQUE, title TEXT NOT NULL, summary TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0,1)));
        CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY, video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE, position INTEGER NOT NULL, prompt TEXT NOT NULL, answer TEXT NOT NULL, solution TEXT NOT NULL, UNIQUE(video_id,position));
        ''')
        db.execute('DELETE FROM chapters')
        for ci, chapter in enumerate(chapters, 1):
            db.execute('INSERT INTO chapters(title,summary,position) VALUES(?,?,?)', (chapter['title'], chapter.get('summary', ''), ci))
            cid = db.execute('SELECT id FROM chapters WHERE position=?', (ci,)).fetchone()[0]
            for ti, topic in enumerate(chapter['topics'], 1):
                db.execute('INSERT INTO topics(chapter_id,section,title,summary,position) VALUES(?,?,?,?,?)', (cid, topic['section'], topic['title'], topic['summary'], ti))
                tid = db.execute('SELECT id FROM topics WHERE chapter_id=? AND section=?', (cid, topic['section'])).fetchone()[0]
                for video in topic.get('videos', []):
                    db.execute('INSERT INTO videos(id,topic_id,url,title,summary,done) VALUES(?,?,?,?,?,?)', (video['id'], tid, video['url'], video['title'], video['summary'], done_by_url.get(video['url'], 0)))
                    for qi, question in enumerate(video.get('questions', []), 1):
                        db.execute('INSERT INTO questions(video_id,position,prompt,answer,solution) VALUES(?,?,?,?,?)', (video['id'], qi, question['prompt'], question['answer'], question['solution']))
        db.commit()
        exported = []
        for cid, title, summary in db.execute('SELECT id,title,summary FROM chapters ORDER BY position'):
            topics = []
            for tid, section, topic_title, topic_summary in db.execute('SELECT id,section,title,summary FROM topics WHERE chapter_id=? ORDER BY position', (cid,)):
                videos = []
                for vid, url, vtitle, vsummary, done in db.execute('SELECT id,url,title,summary,done FROM videos WHERE topic_id=? ORDER BY id', (tid,)):
                    questions = [dict(prompt=q[0], answer=q[1], solution=q[2]) for q in db.execute('SELECT prompt,answer,solution FROM questions WHERE video_id=? ORDER BY position', (vid,))]
                    videos.append(dict(id=vid, url=url, title=vtitle, summary=vsummary, done=bool(done), questions=questions))
                topics.append(dict(section=section, title=topic_title, summary=topic_summary, videos=videos))
            exported.append(dict(title=title, summary=summary, topics=topics))
        OUT.write_text(json.dumps(exported, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    build()
