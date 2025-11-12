from flask import Flask,redirect,request,render_template,session,url_for,flash
# import pyodbc
import mysql.connector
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

def get_db_connection() :

    conn = mysql.connector.connect(
        host="localhost",
        user="root",       
        password="ShivajiPSPK#36",       
        database="notesdb" 
    )
    return conn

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
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute("select * from users where username=%s or email=%s",(username,email))
        row=cursor.fetchone()
        if row:
            flash('username and password already existed')
            return redirect('/login')
        
        cursor.execute('INSERT INTO users (username, email, password) VALUES (%s, %s, %s)', (username, email, hash_pass))
        conn.commit()
        conn.close()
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
        
        conn=get_db_connection()
        cursor=conn.cursor(dictionary=True)
        
        cursor.execute('select * from users where username=%s',(username,))
        row=cursor.fetchone()

        if row and check_password_hash(row['password'],password):
            session['user_id']=row['id']
            session['username']=row['username']
            session.permanent=True
            # Cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
            flash(f"Welcome, {row['username']}!", "success")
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

        conn=get_db_connection()
        cursor=conn.cursor(dictionary=True)
        cursor.execute('select *from users where email=%s',(email,))
        row=cursor.fetchone()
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
        conn=get_db_connection()
        cursor=conn.cursor(dictionary=True)
        cursor.execute('update users set password=%s where email=%s',(hassed_pwd,email))
        conn.commit()
        conn.close()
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
        

        conn=get_db_connection()
        cursor=conn.cursor(dictionary=True)
        cursor.execute('insert into posts(title,content,user_id) values(%s,%s,%s)',(title,content,user_id))
        conn.commit()
        conn.close()
        flash('notes added sucess fully','success')
        return redirect('/viewall')
    return render_template('addnote.html')

@app.route('/viewall')
def viewall():
    if 'user_id' not in session:
        flash('please register','danger')
        return redirect('/login')
    
    user_id=session['user_id']

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute('select *from posts where user_id=%s',(user_id,))
    rows=cursor.fetchall()
    # shivaji.close()
    return render_template('viewnote.html', rows1=rows)

@app.route('/viewnotes/<int:id>',methods=['GET','POST'])
def viewnotes(id):
    if 'user_id' not in session:
        flash('login first')
        return redirect('/login')
    
    user_id=session['user_id']
    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("select * from posts  where id=%s and user_id=%s",(id,user_id))
    row=cursor.fetchone()
    if not row:
        flash('no notes')
        return redirect('/login')
    
    return render_template('singlenote.html',row=row)

@app.route('/updatenote/<int:id>',methods=['GET','POST'])
def updatenote(id):
    if 'user_id' not in session:
        flash('login first')
        return redirect('/login')

   

    user_id=session['user_id']
    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute('select * from posts  where id=%s and user_id=%s',(id,user_id))
    row=cursor.fetchone()

    if not row:
        flash('first add one notes')
        return redirect('/viewall')
    if request.method=='POST':
        title=request.form['title'].strip()
        content=request.form['content'].strip()
        if not title or not content:
            flash('please fill all feilds first')
            return redirect(url_for ('updatenote',id=id))
        
        conn=get_db_connection()
        cursor=conn.cursor(dictionary=True)
        cursor.execute('update posts set title=%s , content=%s where id=%s and user_id=%s',(title,content,id,user_id))
        conn.commit()
        conn.close()
        flash('update completed sucessfully','success')
        return redirect(url_for('viewall'))
    return render_template('updatenote.html',row=row)
    
@app.route('/deletenote/<int:id>',methods=['POST'])
def deletenote(id):
    if 'user_id' not in session:
        return redirect('/login')
    
    user_id=session['user_id']
    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute('DELETE FROM posts WHERE id=%s AND user_id=%s', (id, user_id))
    conn.commit()
    conn.close()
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
    
    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute('INSERT INTO submissions (name, email,Message) VALUES (%s, %s, %s)', (name, email,Message))
    conn.commit()
    conn.close()
    flash('Thanks for your feedback','success')
    return redirect('/login')

@app.route('/search',methods=['GET','POST'])
def search():
    if request.method=='POST':
        keyword=request.form['keyword'].strip()

        if not re.match("^[a-zA-Z0-9]+$",keyword):
            flash("invalid pattern ",'danger')
            return redirect('/search')

        id=session['user_id']
        search_keyword = f"%{keyword}%"
        conn=get_db_connection()
        cursor=conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM posts WHERE user_id = %s AND (title LIKE %s OR content LIKE %s);',(id,search_keyword,search_keyword))   
        row=cursor.fetchall()
        if not row:
            flash('No data','danger')
        return render_template('result.html',rows1=row)
    return render_template('search.html')
if __name__=='__main__':
    app.run(debug=True)