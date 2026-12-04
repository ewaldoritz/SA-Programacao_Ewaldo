from flask import Flask, request, render_template, redirect, url_for
from pathlib import Path
import sqlite3
BASE_DIR = Path(__file__).resolve().parent.parent
app = Flask(__name__, 
template_folder=BASE_DIR / 'interface' / 'templates',
static_folder=BASE_DIR / 'interface' / 'static'
)
# #
DB_PATH = BASE_DIR / 'database.db'
def db_readLogin(username):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT userID, username, password FROM users WHERE username = ?",
            (username,)
        )
        return cursor.fetchone()    
def db_userRead(id):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT userID, username FROM users WHERE userID = ?",
            (id,)
        )
        return cursor.fetchone()
def user_check(compare):
    if compare is None:                      # username not found in the database
        return False

    username = request.form.get('username')
    password = request.form.get('password')

    return username == compare[1] and password == compare[2]
# ============================================
# Rotas
# ============================================
@app.route('/Login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        compare = db_readLogin(request.form.get('username'))
        if user_check(compare):
            userID = compare[0] 
            return redirect(url_for('dashboard',  userid = userID))
        return render_template('login.html', error = 'Error')
    else:   
        return render_template('login.html')  
@app.route('/Dashboard', methods=['POST', 'GET'])
def dashboard():
    userID = request.args.get('userid')
    user = db_userRead(userID)
    return render_template('dashboard.html', user = user )
# ============================================
# Nativo Flask
# ============================================
if __name__ == "__main__":
    app.run(debug=True) 

