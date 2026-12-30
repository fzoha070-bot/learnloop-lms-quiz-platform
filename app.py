"""LearnLoop • Team 7"""
import os,sqlite3,secrets,re,csv,io,json
from pathlib import Path
from flask import Flask,request,session,g,abort,redirect,flash,render_template,Response
from werkzeug.security import generate_password_hash,check_password_hash
from courses import samples

app=Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex(32),SESSION_COOKIE_SAMESITE='Strict',MAX_CONTENT_LENGTH=100000)
DB=os.getenv('LEARN_DB',str(Path(__file__).with_name('learn.db')))

def connect():
    db=sqlite3.connect(DB,timeout=10)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db

def setup():
    db=connect()
    with db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,email TEXT UNIQUE,password TEXT,role TEXT);
        CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY,title TEXT,description TEXT,published INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY,cid INTEGER REFERENCES courses,title TEXT,body TEXT);
        CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY,cid INTEGER REFERENCES courses,
            prompt TEXT,options TEXT,answer INTEGER,explanation TEXT);
        CREATE TABLE IF NOT EXISTS enrolled(uid INTEGER REFERENCES users,cid INTEGER REFERENCES courses,PRIMARY KEY(uid,cid));
        CREATE TABLE IF NOT EXISTS progress(uid INTEGER REFERENCES users,lid INTEGER REFERENCES lessons,PRIMARY KEY(uid,lid));
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,uid INTEGER REFERENCES users,cid INTEGER REFERENCES courses,
            answers TEXT,score INTEGER,total INTEGER,nonce TEXT UNIQUE,created TEXT DEFAULT(datetime('now','+330 minutes')));
        """)
        if not db.execute('SELECT 1 FROM users').fetchone():
            for name,role in [('Asha','student'),('Ravi','instructor'),('Coordinator','admin')]:
                db.execute('INSERT INTO users VALUES(NULL,?,?,?,?)',
                    (name,role+'@demo.test',generate_password_hash('Team7Demo!'),role))
            for title,desc,lessons,questions in samples:
                cid=db.execute('INSERT INTO courses VALUES(NULL,?,?,1)',(title,desc)).lastrowid
                for name,body in lessons:
                    db.execute('INSERT INTO lessons VALUES(NULL,?,?,?)',(cid,name,body))
                for prompt,options,key,why in questions:
                    db.execute('INSERT INTO questions VALUES(NULL,?,?,?,?,?)',(cid,prompt,json.dumps(options),key,why))
    db.close()
setup()

@app.before_request
def begin():
    g.db=connect()
    session.setdefault('token',secrets.token_hex(24))
    g.user=g.db.execute('SELECT * FROM users WHERE id=?',(session.get('uid'),)).fetchone()
    if request.method=='POST':
        if session['token']!=request.form.get('token'):
            abort(403,'Please refresh before submitting.')
        if not g.user and request.path not in ('/login','/register'):
            abort(403)

@app.teardown_request
def close(exc):
    if 'db' in g:
        g.db.close()

def field(key,limit=100,optional=False):
    s=request.form.get(key,'').strip()
    if len(s)>limit or (not optional and not s):
        raise ValueError('Check '+key)
    return s

@app.post('/login')
@app.post('/register')
def login():
    email=request.form.get('email','').lower().strip()
    pw=request.form.get('password','')
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or len(email)>150 or not 8<=len(pw)<=128:
        flash('Use a valid email and an 8-128 character password.')
        return redirect('/')
    if request.path=='/register':
        try:
            with g.db:
                g.db.execute("INSERT INTO users VALUES(NULL,?,?,?,'student')",
                    (field('name'),email,generate_password_hash(pw)))
        except (sqlite3.IntegrityError,ValueError):
            flash('Check your name or sign in with your existing email.')
            return redirect('/')
    user=g.db.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
    if user and check_password_hash(user['password'],pw):
        session.clear()
        session['uid']=user['id']
    else:
        flash('Incorrect email or password.')
    return redirect('/')

@app.post('/logout')
def logout():
    session.clear()
    return redirect('/')


def rows(sql,*params):
    return g.db.execute(sql,params).fetchall()

def one(sql,*params):
    return g.db.execute(sql,params).fetchone()

def require(*roles):
    if not g.user or g.user['role'] not in roles:
        abort(403)

def course(cid):
    require('student','admin','instructor')
    c=one('SELECT * FROM courses WHERE id=?',cid)
    if not c or (not c['published'] and g.user['role']=='student'):
        abort(404)
    return c

def enrolled(cid):
    return one('SELECT 1 FROM enrolled WHERE uid=? AND cid=?',g.user['id'],cid)

def lessons(cid):
    return rows('SELECT * FROM lessons WHERE cid=? ORDER BY id',cid)

def questions(cid):
    result=[]
    for q in rows('SELECT * FROM questions WHERE cid=? ORDER BY id',cid):
        result.append(dict(dict(q),options=json.loads(q['options'])))
    return result

def done():
    return {r['lid'] for r in rows('SELECT lid FROM progress WHERE uid=?',g.user['id'])}

def records():
    student=g.user['role']=='student'
    return rows("""SELECT a.*,u.name,u.email,c.title FROM attempts a JOIN users u ON a.uid=u.id
        JOIN courses c ON c.id=a.cid WHERE ?=0 OR a.uid=? ORDER BY a.id DESC""",int(student),g.user['id'])

@app.get('/')
def home():
    if not g.user:
        return render_template('login.html')
    courses=rows("""SELECT c.*, (SELECT count(*) FROM lessons WHERE cid=c.id) n,
        (SELECT count(*) FROM questions WHERE cid=c.id) q,
        (SELECT count(*) FROM enrolled WHERE cid=c.id) learners,
        (SELECT count(*) FROM enrolled WHERE cid=c.id AND uid=?) joined,
        (SELECT count(*) FROM progress p JOIN lessons l ON p.lid=l.id WHERE l.cid=c.id AND p.uid=?) finished
        FROM courses c WHERE published=1 OR ?!='student' ORDER BY c.id""",
        g.user['id'],g.user['id'],g.user['role'])
    users=rows('SELECT name,email,role FROM users') if g.user['role']=='admin' else []
    history=records()
    return render_template('home.html',courses=courses,history=history,users=users,
        passed=sum(a['score']*100>=60*a['total'] for a in history))

@app.post('/create')
def create():
    require('admin','instructor')
    try:
        with g.db:
            cid=g.db.execute('INSERT INTO courses(title,description) VALUES(?,?)',
                (field('title'),field('description',350))).lastrowid
        return redirect('/course/'+str(cid))
    except ValueError as e:
        flash(str(e))
        return redirect('/')

@app.get('/course/<int:cid>')
def view(cid):
    c=course(cid)
    return render_template('course.html',c=c,joined=enrolled(cid),ls=lessons(cid),qs=questions(cid),done=done())

@app.post('/course/<int:cid>/<action>')
def update(cid,action):
    try:
        with g.db:
            g.db.execute('BEGIN IMMEDIATE')
            c=course(cid)
            uid=g.user['id']
            if action=='enroll':
                require('student')
                g.db.execute('INSERT OR IGNORE INTO enrolled VALUES(?,?)',(uid,cid))
            elif action=='finish':
                require('student')
                lid=field('lid')
                if not enrolled(cid) or not one('SELECT id FROM lessons WHERE id=? AND cid=?',lid,cid):
                    abort(403)
                g.db.execute('INSERT OR IGNORE INTO progress VALUES(?,?)',(uid,lid))
            else:
                require('instructor','admin')
                if c['published']:
                    abort(403)
                if action=='lesson':
                    g.db.execute('INSERT INTO lessons VALUES(NULL,?,?,?)',(cid,field('title'),field('body',6000)))
                elif action=='question':
                    options=[field('opt'+str(i),250) for i in range(4)]
                    key=field('answer')
                    if len(set(x.casefold() for x in options))!=4 or key not in ['0','1','2','3']:
                        raise ValueError('Provide four different options and one correct choice.')
                    g.db.execute('INSERT INTO questions VALUES(NULL,?,?,?,?,?)',
                        (cid,field('prompt',500),json.dumps(options),int(key),field('explanation',600)))
                elif action=='publish':
                    if not lessons(cid) or not questions(cid):
                        raise ValueError('Add a lesson and a question before publishing.')
                    g.db.execute('UPDATE courses SET published=1 WHERE id=?',(cid,))
                elif action in ('delete_lesson','delete_question'):
                    table='lessons' if action=='delete_lesson' else 'questions'
                    g.db.execute('DELETE FROM '+table+' WHERE cid=? AND id=?',(cid,field('id')))
                else:
                    abort(404)
        flash('Saved.')
    except ValueError as e:
        flash(str(e))
    return redirect('/course/'+str(cid))

@app.route('/quiz/<int:cid>',methods=['GET','POST'])
def quiz(cid):
    require('student')
    c=course(cid)
    if not enrolled(cid) or not {l['id'] for l in lessons(cid)}.issubset(done()):
        abort(403)
    qs=questions(cid)
    key='attempt_'+str(cid)
    if request.method=='GET':
        nonce=session.setdefault(key,secrets.token_hex(16))
        return render_template('quiz.html',c=c,qs=qs,nonce=nonce)
    nonce=request.form.get('nonce')
    if not nonce or nonce!=session.get(key):
        abort(409,'Already submitted. Start a new quiz from the course.')
    picks=[request.form.get('q'+str(q['id'])) for q in qs]
    if any(p not in ['0','1','2','3'] for p in picks):
        abort(400,'Answer every question.')
    answers=list(map(int,picks))
    score=sum(a==q['answer'] for a,q in zip(answers,qs))
    try:
        with g.db:
            aid=g.db.execute('INSERT INTO attempts(uid,cid,answers,score,total,nonce) VALUES(?,?,?,?,?,?)',
                (g.user['id'],cid,json.dumps(answers),score,len(qs),nonce)).lastrowid
    except sqlite3.IntegrityError:
        abort(409)
    session.pop(key)
    return redirect('/result/'+str(aid))

@app.get('/result/<int:aid>')
def result(aid):
    require('student','instructor','admin')
    a=one('SELECT a.*,u.name FROM attempts a JOIN users u ON a.uid=u.id WHERE a.id=?',aid)
    if not a or (g.user['role']=='student' and a['uid']!=g.user['id']):
        abort(403)
    return render_template('result.html',a=a,c=course(a['cid']),qs=questions(a['cid']),answers=json.loads(a['answers']))

@app.get('/scores.csv')
def export():
    require('student','instructor','admin')
    out=io.StringIO()
    w=csv.writer(out)
    w.writerow(['Name','Email','Course','Correct','Total','Percent','Result','Submitted IST'])
    for a in records():
        pct=100*a['score']/a['total']
        values=[a['name'],a['email'],a['title'],a['score'],a['total'],round(pct,2),'Pass' if pct>=60 else 'Retry',a['created']]
        w.writerow(["'"+str(x) if str(x).lstrip().startswith(('=','+','-','@')) else x for x in values])
    return Response('\ufeff'+out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=scores.csv'})

if __name__=='__main__':
    app.run(host='127.0.0.1',port=8007)
