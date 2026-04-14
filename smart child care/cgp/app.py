from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
from datetime import date, datetime
import MySQLdb.cursors
import json

app = Flask(__name__)
app.secret_key = "supersecretkey"

# -------------------- MySQL Config --------------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''  # your MySQL password
app.config['MYSQL_DB'] = 'child_tracker' #your database name
mysql = MySQL(app)
bcrypt = Bcrypt(app)

# -------------------- Utilities --------------------
def calculate_age_years_months(dob: date, on_date: date):
    years = on_date.year - dob.year
    months = on_date.month - dob.month
    days = on_date.day - dob.day
    if days < 0:
        months -= 1
    if months < 0:
        years -= 1
        months += 12
    return years, months

def get_age_in_months(dob: date, on_date: date):
    years = on_date.year - dob.year
    months = on_date.month - dob.month
    if on_date.day < dob.day:
        months -= 1
    return years * 12 + months

def validate_height_weight_by_age(age_months: int, height_cm: float, weight_kg: float):
    groups = [
        ((0,6),(45,75,2,10)),
        ((7,12),(60,80,5,12)),
        ((13,24),(70,95,7,14)),
        ((25,60),(85,110,10,20)),
        ((61,120),(105,140,18,35)),
        ((121,180),(130,175,30,70)),
        ((181,10000),(130,210,30,200))
    ]
    for (amin, amax), (min_h, max_h, min_w, max_w) in groups:
        if amin <= age_months <= amax:
            if not (min_h <= height_cm <= max_h):
                return False, f"Height {height_cm} cm unusual for age."
            if not (min_w <= weight_kg <= max_w):
                return False, f"Weight {weight_kg} kg unusual for age."
            return True, "OK"
    return True, "OK"

# -------------------- Auth --------------------


@app.route('/')
def home():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))
    return render_template('home.html', current_year=datetime.now().year)




@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        if not name or not email or not password:
            flash("Fill all fields", "warning")
            return redirect(url_for('register'))
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT id FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            flash("Email already registered.", "warning")
            cur.close()
            return redirect(url_for('register'))
        pw_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        cur.execute("INSERT INTO users(name,email,password) VALUES(%s,%s,%s)", (name, email, pw_hash))
        mysql.connection.commit()
        cur.close()
        flash("Registration successful!", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT id, name, password, role FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()

        if user and bcrypt.check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['role'] = user['role']  # ✅ Save role in session
            flash("Logged in successfully", "success")

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))  # ✅ Admin dashboard
            else:
                return redirect(url_for('dashboard'))

        flash("Invalid credentials", "danger")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out", "info")
    return redirect(url_for('home'))

# --------------------ADMIN  Dashboard --------------------

@app.route('/admin-dashboard')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Access denied", "danger")
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT id, name, email, role, created_at FROM users ORDER BY id DESC")
    users = cur.fetchall()
    cur.close()

    return render_template('admin_dashboard.html', users=users, name=session.get('user_name'))

#ADMIN USER DELETE
@app.route('/admin/delete_user/<int:uid>', methods=['POST'])
def admin_delete_user(uid):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Access denied", "danger")
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM users WHERE id=%s AND role!='admin'", (uid,))
    mysql.connection.commit()
    cur.close()
    flash("User deleted successfully", "success")
    return redirect(url_for('admin_dashboard'))


#ADMIN USER EDIT
@app.route('/admin/edit_user/<int:uid>', methods=['GET', 'POST'])
def admin_edit_user(uid):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Access denied", "danger")
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT id, name, email, role FROM users WHERE id=%s", (uid,))
    user = cur.fetchone()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        role = request.form['role']

        cur.execute("UPDATE users SET name=%s, email=%s, role=%s WHERE id=%s",
                    (name, email, role, uid))
        mysql.connection.commit()
        cur.close()
        flash("User updated successfully", "success")
        return redirect(url_for('admin_dashboard'))

    cur.close()
    return render_template('admin_edit_user.html', user=user)


# -------------------- Dashboard --------------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM children WHERE user_id=%s ORDER BY id DESC", (session['user_id'],))
    children = cur.fetchall()
    cur.close()
    return render_template('dashboard.html', name=session.get('user_name'), children=children)

# -------------------- Child CRUD --------------------
@app.route('/child/add', methods=['GET', 'POST'])
def child_add():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        f = request.form
        dob = datetime.strptime(f.get('dob'), '%Y-%m-%d').date()
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO children
            (user_id, child_name, gender, dob,
             birth_height, birth_weight, current_height, current_weight, additional_info)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            session['user_id'],
            f.get('child_name'),
            f.get('gender'),
            dob,
            f.get('birth_height') or None,
            f.get('birth_weight') or None,
            f.get('current_height') or None,
            f.get('current_weight') or None,
            f.get('additional_info') or None
        ))
        mysql.connection.commit()
        child_id = cur.lastrowid
        # Insert birth/current growth records
        if f.get('birth_height') or f.get('birth_weight'):
            cur.execute("""
                INSERT INTO growth_records(child_id, record_date, height, weight, note)
                VALUES (%s,%s,%s,%s,%s)
            """, (child_id, dob, f.get('birth_height') or None, f.get('birth_weight') or None, 'Birth Record'))
        if f.get('current_height') or f.get('current_weight'):
            cur.execute("""
                INSERT INTO growth_records(child_id, record_date, height, weight, note)
                VALUES (%s,CURDATE(),%s,%s,%s)
            """, (child_id, f.get('current_height') or None, f.get('current_weight') or None, 'Initial Current Stats'))
        mysql.connection.commit()
        cur.close()
        flash("Child profile saved", "success")
        return redirect(url_for('dashboard'))
    return render_template('child_form.html', child=None)
@app.route('/child/edit/<int:cid>', methods=['GET', 'POST'])
def child_edit(cid):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM children WHERE id=%s AND user_id=%s", (cid, session['user_id']))
    child = cur.fetchone()
    if not child:
        flash("Child not found", "danger")
        cur.close()
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        f = request.form
        dob = datetime.strptime(f.get('dob'), '%Y-%m-%d').date()

        # Update children table
        cur.execute("""
            UPDATE children SET
                child_name=%s, gender=%s, dob=%s,
                birth_height=%s, birth_weight=%s,
                current_height=%s, current_weight=%s,
                additional_info=%s
            WHERE id=%s AND user_id=%s
        """, (
            f.get('child_name'), f.get('gender'), dob,
            f.get('birth_height') or None, f.get('birth_weight') or None,
            f.get('current_height') or None, f.get('current_weight') or None,
            f.get('additional_info') or None, cid, session['user_id']
        ))

        # Update Birth Record if exists
        cur.execute("""
            UPDATE growth_records
            SET height=%s, weight=%s, record_date=%s
            WHERE child_id=%s AND note='Birth Record'
        """, (
            f.get('birth_height') or None,
            f.get('birth_weight') or None,
            dob,
            cid
        ))

        # Update Initial Current Stats if exists
        cur.execute("""
            UPDATE growth_records
            SET height=%s, weight=%s, record_date=CURDATE()
            WHERE child_id=%s AND note='Initial Current Stats'
        """, (
            f.get('current_height') or None,
            f.get('current_weight') or None,
            cid
        ))

        mysql.connection.commit()
        cur.close()

        flash("Child profile updated successfully!", "success")
        return redirect(url_for('growth_list', cid=cid))

    cur.close()
    return render_template('child_form.html', child=child)



#------------growth list------------

@app.route('/growth/<int:cid>')
def growth_list(cid):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM children WHERE id=%s AND user_id=%s", (cid, session['user_id']))
    child = cur.fetchone()
    if not child:
        flash("Child not found", "danger")
        cur.close()
        return redirect(url_for('dashboard'))

    cur.execute("SELECT id, record_date, height, weight, note FROM growth_records WHERE child_id=%s ORDER BY record_date ASC", (cid,))
    records = cur.fetchall()

    cur.close()

    # Convert DB results safely to float
    dates = [r['record_date'].strftime("%Y-%m-%d") for r in records if r['record_date']]
    heights = [float(r['height']) if r['height'] is not None else 0.0 for r in records]
    weights = [float(r['weight']) if r['weight'] is not None else 0.0 for r in records]

    gender = child['gender'].lower()
    dob = child['dob']

    # WHO median values
    who_ranges = {
        'male': {
            'height': {0: 45, 6: 65, 12: 75, 24: 90, 36: 100, 48: 110, 60: 120},
            'weight': {0: 2.5, 6: 7.5, 12: 10, 24: 12, 36: 15, 48: 18, 60: 20}
        },
        'female': {
            'height': {0: 44, 6: 64, 12: 74, 24: 89, 36: 99, 48: 109, 60: 119},
            'weight': {0: 2.4, 6: 7, 12: 9.5, 24: 11.5, 36: 14, 48: 17, 60: 19.5}
        }
    }

    # ---------------- Compute overall status ----------------
    height_diffs = []
    weight_diffs = []

    for h, w, r in zip(heights, weights, records):
        if h == 0 or w == 0:
            continue  # Skip missing values

        # Calculate age in months
        age_months = (r['record_date'].year - dob.year) * 12 + (r['record_date'].month - dob.month)
        if r['record_date'].day < dob.day:
            age_months -= 1

        # Nearest WHO median values
        h_keys = sorted(who_ranges[gender]['height'].keys())
        h_limit = max([k for k in h_keys if k <= age_months])
        w_keys = sorted(who_ranges[gender]['weight'].keys())
        w_limit = max([k for k in w_keys if k <= age_months])

        h_median = who_ranges[gender]['height'][h_limit]
        w_median = who_ranges[gender]['weight'][w_limit]

        # ✅ Fix: Convert both to float to avoid Decimal/float mismatch
        height_diffs.append(float(h) - float(h_median))
        weight_diffs.append(float(w) - float(w_median))

    # Average difference
    avg_height_diff = sum(height_diffs) / len(height_diffs) if height_diffs else 0
    avg_weight_diff = sum(weight_diffs) / len(weight_diffs) if weight_diffs else 0

    # ---------------- Parent Notes ----------------
    parent_note = {'height': [], 'weight': []}
    status_color = "green"

    # Height notes
    if avg_height_diff < 0:
        parent_note['height'].append(f"Child's average height is below WHO median by {abs(avg_height_diff):.1f} cm")
        parent_note['height'].append("Consider nutritious meals and regular growth monitoring")
        status_color = 'red'
    elif avg_height_diff == 0:
        parent_note['height'].append("Child's average height matches WHO median")
        parent_note['height'].append("Growth is on track, keep healthy habits")
    else:
        parent_note['height'].append(f"Child's average height is above WHO median by {avg_height_diff:.1f} cm")
        parent_note['height'].append("Good growth, maintain balanced nutrition and activity")

    # Weight notes
    if avg_weight_diff < 0:
        parent_note['weight'].append(f"Child's average weight is below WHO median by {abs(avg_weight_diff):.1f} kg")
        parent_note['weight'].append("Ensure adequate nutrition and regular checkups")
        status_color = 'red'
    elif avg_weight_diff == 0:
        parent_note['weight'].append("Child's average weight matches WHO median")
        parent_note['weight'].append("Healthy weight, continue balanced diet")
    else:
        parent_note['weight'].append(f"Child's average weight is above WHO median by {avg_weight_diff:.1f} kg")
        parent_note['weight'].append("Good weight, maintain activity and nutrition balance")

    # WHO medians for chart
    who_heights = [
        who_ranges[gender]['height'][
            max(k for k in sorted(who_ranges[gender]['height'].keys())
                if k <= ((r['record_date'].year - dob.year) * 12 + (r['record_date'].month - dob.month)))
        ]
        for r in records
    ]

    who_weights = [
        who_ranges[gender]['weight'][
            max(k for k in sorted(who_ranges[gender]['weight'].keys())
                if k <= ((r['record_date'].year - dob.year) * 12 + (r['record_date'].month - dob.month)))
        ]
        for r in records
    ]

    return render_template(
        'growth_list.html',
        child=child,
        records=records,
        dates=dates,
        heights=heights,
        weights=weights,
        cid=cid,
        status_color=status_color,
        parent_note=parent_note,
        who_heights=who_heights,
        who_weights=who_weights
    )
@app.route('/growth/delete/<int:rid>/<int:cid>', methods=['POST'])
def growth_delete(rid, cid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM growth_records WHERE id=%s AND child_id=%s", (rid, cid))
    mysql.connection.commit()
    cur.close()
    flash("Record deleted successfully", "success")
    return redirect(url_for('growth_list', cid=cid))



@app.route('/growth/add/<int:cid>',methods=['GET', 'POST'])
def growth_add(cid):
    # Fetch child data from the correct table
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT * FROM children WHERE id = %s AND user_id = %s", (cid, session['user_id']))
    child = cursor.fetchone()

    if not child:
        flash("Child not found", "danger")
        cursor.close()
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        record_date = request.form['record_date']
        height = request.form['height']
        weight = request.form['weight']
        note = request.form['note']

        # Save to the correct growth table
        cursor.execute("""
            INSERT INTO growth_records(child_id, record_date, height, weight, note)
            VALUES (%s, %s, %s, %s, %s)
        """, (cid, record_date, height, weight, note))
        mysql.connection.commit()
        cursor.close()
        flash('Growth record added successfully!', 'success')
        return redirect(url_for('growth_list', cid=cid))

    cursor.close()
    return render_template('growth_add.html', child=child, cid=cid)



# -------------------- Milestones --------------------
AGE_GROUPS = [
    (0, 6, '0-6_months'),
    (7, 12, '6-12_months'),
    (13, 24, '1-2_years'),
    (25, 36, '2-3_years'),
    (37, 48, '3-4_years'),
    (49, 60, '4-5_years')
]

DEFAULT_QUESTIONS = {
    '0-6_months': [
        "Lifts head while on tummy",
        "Follows moving objects with eyes",
        "Smiles in response to faces",
        "Coos or gurgles",
        "Brings hands to mouth",
        "Holds head steady when supported",
        "Opens hands to grasp objects",
        "Turns toward sounds",
        "Shows interest in faces",
        "Cries differently for needs",
        "Makes vowel sounds",
        "Recognizes parent's voice",
        "Responds to visual stimuli",
        "Moves arms and legs actively",
        "Follows objects with eyes horizontally"
    ],
    '6-12_months': [
        "Sits without support",
        "Crawls or scoots",
        "Pulls to stand",
        "Babbles with different sounds",
        "Responds to name",
        "Shows object permanence",
        "Picks up small objects with thumb and finger",
        "Imitates gestures",
        "Points to objects",
        "Understands simple words",
        "Waves goodbye",
        "Uses simple gestures",
        "Explores surroundings",
        "Stands with support",
        "May take first steps"
    ],
    '1-2_years': [
        "Walks independently",
        "Says simple words",
        "Points to objects when named",
        "Imitates actions",
        "Begins to show defiance",
        "Runs short distances",
        "Climbs onto furniture",
        "Uses 2-word sentences",
        "Follows simple instructions",
        "Shows interest in other children",
        "Feeds self with spoon",
        "Shows increasing independence",
        "Stacks blocks",
        "Recognizes familiar pictures",
        "Begins pretend play"
    ],
    '2-3_years': [
        "Runs and climbs well",
        "Speaks in short sentences",
        "Follows two-step instructions",
        "Begins toilet training",
        "Shows imagination in play",
        "Jumps with both feet",
        "Kicks a ball",
        "Builds simple towers",
        "Understands simple concepts of size and shape",
        "Shows affection for peers",
        "Uses plurals and past tense",
        "Can dress with assistance",
        "Draws simple lines and circles",
        "Identifies common objects in pictures",
        "Names familiar people and objects"
    ],
    '3-4_years': [
        "Draws simple shapes",
        "Counts to 10",
        "Understands same/different",
        "Plays cooperatively",
        "Uses sentences of 4+ words",
        "Hops on one foot",
        "Can copy a cross or square",
        "Names some colors",
        "Understands concepts of time",
        "Follows three-step instructions",
        "Uses pronouns correctly",
        "Shows curiosity and asks questions",
        "Pretend play with roles",
        "Can wash hands independently",
        "Can use scissors"
    ],
    '4-5_years': [
        "Writes some letters",
        "Knows colors and shapes",
        "Understands time concepts",
        "Can dress/undress independently",
        "Can tell a simple story",
        "Counts to 20 or higher",
        "Copies a triangle",
        "Can button clothes",
        "Can draw a person with 2-4 body parts",
        "Recognizes some numbers and letters",
        "Can use fork and spoon properly",
        "Understands opposites",
        "Follows rules in games",
        "Can retell a story in sequence",
        "Shows empathy for others"
    ]
}

def get_age_in_months(dob: date, on_date: date):
    years = on_date.year - dob.year
    months = on_date.month - dob.month
    if on_date.day < dob.day:
        months -= 1
    return years*12 + months

# Milestones Overview with Completion Percentage
@app.route('/milestones_overview/<int:cid>')
def milestones_overview(cid):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM children WHERE id=%s AND user_id=%s", (cid, session['user_id']))
    child = cur.fetchone()
    if not child:
        flash("Child not found", "danger")
        cur.close()
        return redirect(url_for('dashboard'))

    age_months = get_age_in_months(child['dob'], date.today())

    available_groups = []
    summary = {}
    alerts = []

    for amin, amax, label in AGE_GROUPS:
        if amin <= age_months:
            available_groups.append(label)
            # Calculate completion
            cur.execute("""SELECT COUNT(*) as total FROM milestone_questions 
                           WHERE age_group=%s""", (label.replace('_',' '),))
            total = cur.fetchone()['total'] or 0
            cur.execute("""SELECT COUNT(*) as done FROM milestones_records mr
                           JOIN milestone_questions mq ON mq.id=mr.question_id
                           WHERE mr.child_id=%s AND mr.status='achieved' AND mq.age_group=%s""",
                        (cid, label.replace('_',' ')))
            done = cur.fetchone()['done'] or 0
            percent = int(done/total*100) if total else 0
            summary[label] = {'percent': percent}

            # Delay alert: if child older than max age and some pending
            if age_months > amax:
                cur.execute("""SELECT mq.question FROM milestone_questions mq
                               LEFT JOIN milestones_records mr
                               ON mq.id=mr.question_id AND mr.child_id=%s
                               WHERE mq.age_group=%s AND (mr.status IS NULL OR mr.status='pending')""",
                            (cid, label.replace('_',' ')))
                pending = cur.fetchall()
                if pending:
                    alerts.append(f"Delay Alert: {len(pending)} milestone(s) pending for age group {label.replace('_',' ')}")

    cur.close()
    return render_template('milestones_overview.html', child=child, age_groups=available_groups, summary=summary, alerts=alerts)


# Milestone Questions Page
@app.route('/milestone_questions/<int:cid>/<group_label>', methods=['GET','POST'])
def milestone_questions(cid, group_label):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM children WHERE id=%s AND user_id=%s", (cid, session['user_id']))
    child = cur.fetchone()
    if not child:
        flash("Child not found", "danger")
        cur.close()
        return redirect(url_for('dashboard'))

    group_label_db = group_label.replace('_', ' ')

    # Insert default questions if missing
    if group_label in DEFAULT_QUESTIONS:
        for q_text in DEFAULT_QUESTIONS[group_label]:
            cur.execute("SELECT id FROM milestone_questions WHERE question=%s AND age_group=%s",
                        (q_text, group_label_db))
            if not cur.fetchone():
                cur.execute("INSERT INTO milestone_questions(question, age_group) VALUES(%s,%s)",
                            (q_text, group_label_db))
        mysql.connection.commit()

    # Fetch questions and their status
    cur.execute("SELECT id, question FROM milestone_questions WHERE age_group=%s ORDER BY id ASC", (group_label_db,))
    questions = cur.fetchall()
    for q in questions:
        cur.execute("SELECT status FROM milestones_records WHERE child_id=%s AND question_id=%s",
                    (cid, q['id']))
        record = cur.fetchone()
        q['status'] = record['status'] if record else 'pending'

    if request.method == 'POST':
        achieved_ids = request.form.getlist('achieved')
        for q in questions:
            status = 'achieved' if str(q['id']) in achieved_ids else 'pending'
            cur.execute("SELECT id FROM milestones_records WHERE child_id=%s AND question_id=%s",
                        (cid, q['id']))
            existing = cur.fetchone()
            if existing:
                cur.execute("UPDATE milestones_records SET status=%s, record_date=NOW() WHERE id=%s",
                            (status, existing['id']))
            else:
                cur.execute("""INSERT INTO milestones_records
                               (child_id, question_id, age_group, status, record_date)
                               VALUES (%s,%s,%s,%s,NOW())""",
                            (cid, q['id'], group_label_db, status))
        mysql.connection.commit()
        cur.close()
        flash("Milestones saved!", "success")
        # Redirect to overview immediately after saving
        return redirect(url_for('milestones_overview', cid=cid))

    cur.close()
    return render_template('milestone_questions.html', child=child, questions=questions, group_label=group_label)

#child delete
@app.route('/child/delete/<int:cid>', methods=['POST'])
def child_delete(cid):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()
    # Delete the child only if it belongs to the logged-in user
    cur.execute("DELETE FROM children WHERE id=%s AND user_id=%s", (cid, session['user_id']))
    mysql.connection.commit()
    cur.close()

    flash("Child profile deleted successfully.", "success")
    return redirect(url_for('dashboard'))

#----------------------resources-------------------



@app.route('/educational_resources')
def educational_resources():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM educational_resources ORDER BY section, id")
    resources = cur.fetchall()
    cur.close()

    # Group resources by section
    sections = {}
    for res in resources:
        section = res['section']
        if section not in sections:
            sections[section] = []
        sections[section].append(res)

    return render_template('educational_resources.html', sections=sections)



# Admin view of resources
@app.route('/admin/resources')
def admin_resources():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)  # ✅ <-- key change
    cur.execute("SELECT * FROM educational_resources ORDER BY section, id")
    resources = cur.fetchall()
    cur.close()
    
    return render_template('admin_resources.html', resources=resources)


# Add new resource
@app.route('/admin/resources/add', methods=['GET', 'POST'])
def admin_add_resource():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    if request.method == 'POST':
        section = request.form['section']
        title = request.form['title']
        description = request.form['description']
        url = request.form['url']
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO educational_resources (section, title, description, url) VALUES (%s,%s,%s,%s)",
                    (section, title, description, url))
        mysql.connection.commit()
        cur.close()
        flash("Resource added successfully!", "success")
        return redirect(url_for('admin_resources'))
    return render_template('admin_add_resource.html')

@app.route('/admin/resources/edit/<int:rid>', methods=['GET', 'POST'])
def admin_edit_resource(rid):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM educational_resources WHERE id=%s", (rid,))
    resource = cur.fetchone()

    if not resource:
        flash("Resource not found.", "danger")
        cur.close()
        return redirect(url_for('admin_resources'))

    if request.method == 'POST':
        section = request.form['section']
        title = request.form['title']
        description = request.form['description']
        url = request.form['url']
        cur.execute("""
            UPDATE educational_resources
            SET section=%s, title=%s, description=%s, url=%s
            WHERE id=%s
        """, (section, title, description, url, rid))
        mysql.connection.commit()
        cur.close()
        flash("Resource updated successfully!", "success")
        return redirect(url_for('admin_resources'))

    cur.close()
    return render_template('admin_edit_resource.html', resource=resource)


@app.route('/admin/resources/delete/<int:rid>', methods=['POST'])
def admin_delete_resource(rid):
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM educational_resources WHERE id = %s", (rid,))
    mysql.connection.commit()
    cur.close()
    
    flash("Resource deleted successfully!", "success")
    return redirect(url_for('admin_resources'))


# -------------------- Run --------------------
if __name__ == "__main__":
    app.run(debug=True) 



