import os,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
with tempfile.NamedTemporaryFile(dir='.',suffix='.db',delete=False) as tmp:
    os.environ['LEARN_DB']=tmp.name
import app
app.app.testing=True
student,teacher,admin,other=[app.app.test_client() for _ in range(4)]

def post(c,path,code=302,**data):
    with c.session_transaction() as s:
        data['token']=s['token']
    r=c.post(path,data=data)
    assert r.status_code==code,(path,r.status_code)
    if code==302:
        r=c.get(r.location)
        assert r.status_code==200
    return r.get_data(as_text=True)

try:
    assert b'instructor@demo.test' in teacher.get('/').data
    assert student.get('/scores.csv').status_code==403
    for c,role in [(student,'student'),(teacher,'instructor'),(admin,'admin')]:
        c.get('/')
        page=post(c,'/login',email=role+'@demo.test',password='Team7Demo!')
        assert 'Python foundations' in page
        assert ('Registered users' in page)==(role=='admin')
    other.get('/')
    post(other,'/register',name='Sam',email='sam@example.test',password='testing77')
    post(student,'/create',403)
    post(teacher,'/create',title='Test course',description='Test')
    post(teacher,'/course/4/publish')
    assert student.get('/course/4').status_code==404
    post(teacher,'/course/4/lesson',title='Intro',body='One plus one equals two.')
    post(teacher,'/course/4/question',prompt='1+1?',opt0='1',opt1='2',opt2='3',opt3='4',answer='1',explanation='Count both ones.')
    post(teacher,'/course/4/publish')
    assert student.get('/course/4').status_code==200
    post(teacher,'/course/4/lesson',403)
    assert student.get('/quiz/1').status_code==403
    post(student,'/course/1/enroll')
    post(student,'/course/1/finish',403,lid=3)
    post(student,'/course/1/finish',lid=1)
    assert student.get('/quiz/1').status_code==403
    assert 'Start quiz' in post(student,'/course/1/finish',lid=2)
    for picks,expected in [('00000','20.0%'),('12000','60.0%'),('12031','100.0%')]:
        page=student.get('/quiz/1').get_data(as_text=True)
        assert 'List positions start' not in page and page.count('type="radio"')==20
        with student.session_transaction() as s:
            nonce=s['attempt_1']
        post(student,'/quiz/1',400,nonce=nonce)
        data={'q'+str(i):p for i,p in enumerate(picks,1)}
        page=post(student,'/quiz/1',nonce=nonce,score=5,**data)
        assert expected in page and 'List positions start' in page
        assert ('Passed' in page)==(expected!='20.0%')
        post(student,'/quiz/1',409,nonce=nonce,**data)
    assert other.get('/result/1').status_code==403
    assert b'Asha' not in other.get('/scores.csv').data
    assert b'Asha' in teacher.get('/scores.csv').data
    assert b'100.0%' in admin.get('/result/3').data
    for cid in (2,3):
        post(student,f'/course/{cid}/enroll')
        for lid in (cid*2-1,cid*2):
            post(student,f'/course/{cid}/finish',lid=lid)
        assert student.get(f'/quiz/{cid}').data.count(b'type="radio"')==20
    post(student,'/logout')
    assert student.get('/result/1').status_code==403
    print('All learning, grading, publishing, access and CSV tests passed.')
finally:
    os.unlink(tmp.name)
