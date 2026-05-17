from flask import Flask, render_template, request, redirect, url_for, flash, session
import pyrebase

app = Flask(__name__)
app.secret_key = "mindcare_super_secret_key" 

# Aapki Firebase config
firebaseConfig = {
    "apiKey": "AIzaSyDnfFj-6Pmbiw_HROwbEtwp1TZMbRbnCUk",
    "authDomain": "psyscreen-ai.firebaseapp.com",
    "databaseURL": "https://psyscreen-ai.firebaseio.com",
    "projectId": "psyscreen-ai",
    "storageBucket": "psyscreen-ai.firebasestorage.app",
    "messagingSenderId": "341026846716",
    "appId": "1:341026846716:web:357e048bd9128707e42479"
}

firebase = pyrebase.initialize_app(firebaseConfig)
auth = firebase.auth()

# --- ROUTES ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('username')
        password = request.form.get('password')
        try:
            auth.create_user_with_email_and_password(email, password)
            flash("Account created successfully! Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash("Registration Failed. Email might be in use or password too weak.", "danger")
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('username')
        password = request.form.get('password')
        try:
            user = auth.sign_in_with_email_and_password(email, password)
            session['user'] = email 
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash("Invalid Credentials. Please try again.", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# 1. NAYA DASHBOARD ROUTE (Home Page)
@app.route('/')
def dashboard():
    if 'user' not in session:
        flash("Please login to access PsyScreen AI.", "warning")
        return redirect(url_for('login'))
    return render_template("dashboard.html", current_user=session['user'])

# 2. DYNAMIC ASSESSMENT ROUTE (Tabs ke liye)
@app.route('/assessment/<test_type>', methods=['GET', 'POST'])
def assessment(test_type):
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        report = {}

        # 1. HAM-A (Anxiety)
        if test_type == 'hama':
            score = sum(int(request.form.get(f'hama{i}', 0)) for i in range(1, 15))
            if score <= 13: status = "Normal"
            elif score <= 17: status = "Mild"
            elif score <= 24: status = "Moderate"
            elif score <= 30: status = "Severe"
            else: status = "Extreme"
            report = {"scale": "Hamilton Anxiety Rating Scale (HAM-A)", "score": score, "status": status}

        # 2. HAM-D (Depression)
        elif test_type == 'hamd':
            score = sum(int(request.form.get(f'hamd{i}', 0)) for i in range(1, 18))
            if score <= 7: status = "Normal / No depression"
            elif score <= 13: status = "Mild depression"
            elif score <= 18: status = "Moderate depression"
            elif score <= 22: status = "Severe depression"
            else: status = "Very severe depression"
            report = {"scale": "Hamilton Depression Rating Scale (HAM-D)", "score": score, "status": status}

        # 3. Y-BOCS (OCD)
        elif test_type == 'ybocs':
            score = sum(int(request.form.get(f'ybocs{i}', 0)) for i in range(1, 11))
            if score <= 7: status = "Normal"
            elif score <= 15: status = "Mild OCD"
            elif score <= 23: status = "Moderate OCD"
            elif score <= 31: status = "Severe OCD"
            else: status = "Extreme OCD"
            report = {"scale": "Yale-Brown Obsessive Compulsive Scale (Y-BOCS)", "score": score, "status": status}

        # 4. SSS-8 (Somatic)
        elif test_type == 'sss8':
            score = sum(int(request.form.get(f'sss{i}', 0)) for i in range(1, 9))
            if score <= 3: status = "Normal"
            elif score <= 7: status = "Mild"
            elif score <= 11: status = "Moderate"
            elif score <= 15: status = "Severe"
            else: status = "Extreme"
            report = {"scale": "Somatic Symptom Scale - 8 (SSS-8)", "score": score, "status": status}

        return render_template("result.html", result=report, current_user=session['user'])

    return render_template("questionnaire.html", test_type=test_type, current_user=session['user'])

if __name__ == "__main__":
    app.run(debug=True)