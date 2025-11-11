from flask import Flask,redirect,request,render_template,session,url_for,flash
import pyodbc
from werkzeug.security import generate_password_hash,check_password_hash
from datetime import timedelta
from flask_mail import Mail,Message
from itsdangerous import URLSafeTimedSerializer,SignatureExpired
import re

app=Flask(__name__)
app.secret_key='ShivajiPSPK@36'
app.permanent_session_lifetime=timedelta(minutes=20)

app.config['MAIL_SERVER']='smtp.gmail.com'
app.config['MAIL_PORT']=587
app.config['MAIL_USE_TLS']=True
app.config['MAIL_USERNAME']='sivajibandlamudi123@gmail.com'
app.config['MAIL_PASSWORD']='dszz qlsu tvqc qwxo'

mail=Mail(app)
s=URLSafeTimedSerializer(app.secret_key)

server='localhost\\SQLEXPRESS'
username='sa'
passward='ShivajiPSPK#36'
database='chiru'    

conn_str=f'DRIVER={{ODBC Driver 17 for SQL Server}};server={server};database={database};uid={username};pwd={passward}'
shivaji=pyodbc.connect(conn_str)
Cursor=shivaji.cursor()

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect('/viewall')
    return redirect('/login')

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username'].strip()
        email=request.form['email'].strip()
        password=request.form['password']

        if not username or not email or not password:
            flash('please fill all feilds','danger')
            return redirect('/register')
        
        hash_pass=generate_password_hash(password)

        Cursor.execute("select * from users363 where username=? or email=?",(username,email))
        row=Cursor.fetchone()
        if row:
            flash('username and password already existed')
            return redirect('/login')
        
        Cursor.execute('insert into users363 values(?,?,?)',(username,email,hash_pass))
        shivaji.commit()
        flash('registration completed sucessfully','success')
        return redirect('/login')
    return render_template('register.html')

@app.route('/login',methods=['GET','POST'])
def login():
    
    if request.method=='POST':
        username=request.form['username'].strip()
        password=request.form['password']

        if not username or not password:
            flash("Please enter username and password.", "danger")
            return redirect('/login')
        
        
        Cursor.execute('select * from users363 where username=?',(username,))
        row=Cursor.fetchone()

        if row and check_password_hash(row[3],password):
            session['user_id']=row[0]
            session['username']=row[1]
            session.permanent=True
            # Cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
            flash(f"Welcome, {row[1]}!", "success")
            return redirect('/viewall')
        else:
            flash( "Invalid username or password.", "danger")
            return redirect('/login')
        
    img='packetprep.png'   
    return  render_template('login.html',img1=img)

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect('/login')

@app.route('/forgot')
def Forgot():
    return render_template('forgot.html')

@app.route('/verify_email',methods=['GET','POST'])
def Verify_email():
    if request.method=='POST':
        email=request.form['email'].strip()

        Cursor.execute('select *from users363 where email=?',(email,))
        row=Cursor.fetchone()
        if not row:
            return redirect('/forgot')

        token=s.dumps(email,salt='password-reset-salt')
    
        link=f'http://localhost:5000/reset_password/{token}'
        msg=Message('password reset request',sender='sivajibandlamudi123@gmail.com',recipients=[email])
        msg.body=(f"click here to reset your password:{link}")
        mail.send(msg)
    return redirect('/login')
    
@app.route('/reset_password/<token>',methods=['GET','POST'])
def Reset_password(token):
    try:
        email = s.loads(token, salt='password-reset-salt', max_age=900)  
    except SignatureExpired:
        return f"link experied try again"
    
    if request.method=='POST':
        password=request.form['pwd']
        cpassword=request.form['cpwd']

        if password!=cpassword:
            return f'password and confirm password is not same <a href="/reset_password/{token}">Try again</a>'
        
        hassed_pwd=generate_password_hash(password)
        Cursor.execute('update users363 set password=? where email=?',(hassed_pwd,email))
        shivaji.commit()
        return redirect('/login')
    return render_template('reset.html')

@app.route('/addnote',methods=['GET','POST'])
def addnote():
    if 'user_id' not in session:
        flash("Please login.", "warning")
        return redirect('/login')
    
    if request.method=='POST':
        title=request.form['title'].strip()
        content=request.form['content'].strip()
        user_id=session['user_id']

        if not title or not content:
            flash('please fill all  fealds','danger')
            return redirect('/addnote')
        
        Cursor.execute('insert into notess(title,content,user_id) values(?,?,?)',(title,content,user_id))
        shivaji.commit()
        # shivaji.close()
        flash('notes added sucess fully','success')
        return redirect('/viewall')
    return render_template('addnote.html')

@app.route('/viewall')
def viewall():
    if 'user_id' not in session:
        flash('please register','danger')
        return redirect('/login')
    
    user_id=session['user_id']
    Cursor.execute('select *from notess where user_id=?',(user_id,))
    rows=Cursor.fetchall()
    # shivaji.close()
    return render_template('viewnote.html', rows1=rows)

@app.route('/viewnotes/<int:id>',methods=['GET','POST'])
def viewnotes(id):
    if 'user_id' not in session:
        flash('login first')
        return redirect('/login')
    
    user_id=session['user_id']

    Cursor.execute("select * from notess where id=? and user_id=?",(id,user_id))
    row=Cursor.fetchone()
    if not row:
        flash('no notes')
        return redirect('/login')
    
    return render_template('singlenote.html',row=row)

@app.route('/updatenote/<int:id>',methods=['GET','POST'])
def updatenote(id):
    if 'user_id' not in session:
        flash('login first')
        redirect('/login')

   

    user_id=session['user_id']

    Cursor.execute('select * from notess where id=? and user_id=?',(id,user_id))
    row=Cursor.fetchone()

    if not row:
        flash('first add one notes')
        return redirect('/viewall')
    if request.method=='POST':
        title=request.form['title'].strip()
        content=request.form['content'].strip()
        if not title or not content:
            flash('please fill all feilds first')
            return redirect(url_for ('updatenote',id=id))
        

        Cursor.execute('update notess set title=? , content=? where id=? and user_id=?',(title,content,id,user_id))
        shivaji.commit()
        flash('update completed sucessfully','success')
        return redirect(url_for('viewall'))
    return render_template('updatenote.html',row=row)
    
@app.route('/deletenote/<int:id>',methods=['POST'])
def deletenote(id):
    if 'user_id' not in session:
        return redirect('/login')
    
    user_id=session['user_id']
    Cursor.execute('delete from notess where id=? and user_id=?',(id,user_id))
    shivaji.commit()
    flash('note deleted sucess fully','success')

    return redirect('/viewall')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    shivaimg='feedback.jpg'
    return render_template('contact.html',shivaimg=shivaimg)

@app.route('/feedback',methods=['POST'])
def feedback():
    name=request.form['name'].strip()
    email=request.form['email'].strip()
    Message=request.form['message'].strip()
    
    Cursor.execute('insert into Feedback(Name,Email,Message) values(?,?,?)',(name,email,Message))
    shivaji.commit()
    flash('Thanks for your feedback','success')
    return redirect('/login')

@app.route('/search',methods=['GET','POST'])
def search():
    if request.method=='POST':
        keyword=request.form['keyword'].strip()

        if not re.match("^[a-zA-Z0-9]+$",keyword):
            flash("invalid pattern ")

        id=session['user_id']
        search_keyword = f"%{keyword}%"
        Cursor.execute('SELECT *FROM notess WHERE user_id = ? AND (title LIKE ? OR content LIKE ?);',(id,search_keyword,search_keyword))   
        row=Cursor.fetchall()
        if not row:
            flash('No data','danger')
        return render_template('result.html',rows1=row)
    return render_template('search.html')
if __name__=='__main__':
    app.run(debug=True)