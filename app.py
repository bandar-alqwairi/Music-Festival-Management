import os
from datetime import datetime, date
from functools import wraps

import bcrypt
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
from flask import (Flask, abort, flash, redirect, render_template,
                   request, session, url_for)

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')

STAFF = ['admin', 'employee']
EQUIPMENT_ROLES = ['admin', 'employee', 'technical_staff']
EVERYONE = ['admin', 'employee', 'technical_staff', 'customer']
EQUIPMENT_STATUSES = ['active', 'maintenance', 'inactive']


def get_connection():
    return psycopg2.connect(os.environ['DATABASE_URL'])


def run(sql, params=None, fetch=True):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                if fetch:
                    return cur.fetchall()
                return cur.rowcount
    finally:
        conn.close()


def run_table(sql, params=None):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql, params)
                columns = [d.name for d in cur.description]
                return columns, cur.fetchall()
    finally:
        conn.close()


def error_text(e):
    if isinstance(e, psycopg2.errors.ForeignKeyViolation):
        return 'This record is linked to other records, so the operation is not allowed.'
    if isinstance(e, psycopg2.errors.UniqueViolation):
        return 'This value already exists.'
    if isinstance(e, psycopg2.errors.CheckViolation):
        return 'A value is not allowed by the rule: ' + str(e.diag.constraint_name)
    message = getattr(getattr(e, 'diag', None), 'message_primary', None)
    return message or str(e)


def login_required(roles=None):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if roles and session.get('role') not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


ENTITIES = {
    'festivals': {
        'title': 'Festivals',
        'table': 'festivals',
        'pk': 'festival_id',
        'view': EVERYONE,
        'edit': STAFF,
        'list_sql': """
            SELECT f.festival_id, f.name, f.location, f.start_date, f.end_date,
                   u.name AS organizer
            FROM festivals f
            JOIN users u ON u.user_id = f.user_id
            ORDER BY f.festival_id
        """,
        'fields': [
            {'name': 'name', 'label': 'Name', 'type': 'text'},
            {'name': 'location', 'label': 'Location', 'type': 'text', 'required': False},
            {'name': 'start_date', 'label': 'Start date', 'type': 'date'},
            {'name': 'end_date', 'label': 'End date', 'type': 'date'},
            {'name': 'user_id', 'label': 'Organizer', 'type': 'select',
             'options_sql': """
                SELECT u.user_id AS id, u.name AS label
                FROM users u
                JOIN user_groups ug ON ug.group_id = u.group_id
                WHERE ug.name IN ('admin', 'employee')
                ORDER BY u.name
             """},
        ],
    },
    'venues': {
        'title': 'Venues',
        'table': 'venues',
        'pk': 'venue_id',
        'view': EVERYONE,
        'edit': STAFF,
        'list_sql': """
            SELECT v.venue_id, v.name, v.capacity, f.name AS festival
            FROM venues v
            JOIN festivals f ON f.festival_id = v.festival_id
            ORDER BY v.venue_id
        """,
        'fields': [
            {'name': 'name', 'label': 'Name', 'type': 'text'},
            {'name': 'capacity', 'label': 'Capacity', 'type': 'number', 'step': '1'},
            {'name': 'festival_id', 'label': 'Festival', 'type': 'select',
             'options_sql': "SELECT festival_id AS id, name AS label FROM festivals ORDER BY name"},
        ],
    },
    'artists': {
        'title': 'Artists',
        'table': 'artists',
        'pk': 'artist_id',
        'view': EVERYONE,
        'edit': STAFF,
        'list_sql': "SELECT artist_id, name, genre, country FROM artists ORDER BY artist_id",
        'fields': [
            {'name': 'name', 'label': 'Name', 'type': 'text'},
            {'name': 'genre', 'label': 'Genre', 'type': 'text', 'required': False},
            {'name': 'country', 'label': 'Country', 'type': 'text', 'required': False},
        ],
    },
    'performances': {
        'title': 'Performances',
        'table': 'performances',
        'pk': 'performance_id',
        'view': EVERYONE,
        'edit': STAFF,
        'list_sql': """
            SELECT p.performance_id, f.name AS festival, v.name AS venue,
                   a.name AS artist, p.start_time, p.end_time
            FROM performances p
            JOIN venues v ON v.venue_id = p.venue_id
            JOIN festivals f ON f.festival_id = v.festival_id
            JOIN artists a ON a.artist_id = p.artist_id
            ORDER BY p.start_time
        """,
        'fields': [
            {'name': 'venue_id', 'label': 'Venue', 'type': 'select',
             'options_sql': """
                SELECT v.venue_id AS id, f.name || ' - ' || v.name AS label
                FROM venues v
                JOIN festivals f ON f.festival_id = v.festival_id
                ORDER BY f.name, v.name
             """},
            {'name': 'artist_id', 'label': 'Artist', 'type': 'select',
             'options_sql': "SELECT artist_id AS id, name AS label FROM artists ORDER BY name"},
            {'name': 'start_time', 'label': 'Start time', 'type': 'datetime'},
            {'name': 'end_time', 'label': 'End time', 'type': 'datetime'},
        ],
    },
    'ticket_types': {
        'title': 'Ticket Types',
        'table': 'ticket_types',
        'pk': 'ticket_type_id',
        'view': EVERYONE,
        'edit': STAFF,
        'list_sql': """
            SELECT tt.ticket_type_id, f.name AS festival, tt.name AS ticket_type,
                   tt.price, tt.quantity
            FROM ticket_types tt
            JOIN festivals f ON f.festival_id = tt.festival_id
            ORDER BY tt.ticket_type_id
        """,
        'fields': [
            {'name': 'festival_id', 'label': 'Festival', 'type': 'select',
             'options_sql': "SELECT festival_id AS id, name AS label FROM festivals ORDER BY name"},
            {'name': 'name', 'label': 'Ticket name', 'type': 'text'},
            {'name': 'price', 'label': 'Price', 'type': 'number', 'step': '0.01'},
            {'name': 'quantity', 'label': 'Total quantity', 'type': 'number', 'step': '1'},
        ],
    },
    'equipment': {
        'title': 'Equipment',
        'table': 'equipment',
        'pk': 'equipment_id',
        'view': EQUIPMENT_ROLES,
        'edit': EQUIPMENT_ROLES,
        'list_sql': """
            SELECT e.equipment_id, e.name, e.status, f.name AS festival
            FROM equipment e
            JOIN festivals f ON f.festival_id = e.festival_id
            ORDER BY e.equipment_id
        """,
        'fields': [
            {'name': 'name', 'label': 'Name', 'type': 'text'},
            {'name': 'status', 'label': 'Status', 'type': 'select',
             'choices': EQUIPMENT_STATUSES},
            {'name': 'festival_id', 'label': 'Festival', 'type': 'select',
             'options_sql': "SELECT festival_id AS id, name AS label FROM festivals ORDER BY name"},
        ],
    },
    'ticket_sales': {
        'title': 'Ticket Sales',
        'table': 'ticket_sales',
        'pk': 'sale_id',
        'view': STAFF,
        'edit': STAFF,
        'list_sql': """
            SELECT ts.sale_id, u.name AS customer, f.name AS festival,
                   tt.name AS ticket_type, ts.quantity, ts.sale_date
            FROM ticket_sales ts
            JOIN users u ON u.user_id = ts.user_id
            JOIN ticket_types tt ON tt.ticket_type_id = ts.ticket_type_id
            JOIN festivals f ON f.festival_id = tt.festival_id
            ORDER BY ts.sale_id
        """,
        'fields': [
            {'name': 'user_id', 'label': 'Customer', 'type': 'select',
             'options_sql': """
                SELECT u.user_id AS id, u.name || ' (' || u.email || ')' AS label
                FROM users u
                JOIN user_groups ug ON ug.group_id = u.group_id
                WHERE ug.name = 'customer'
                ORDER BY u.name
             """},
            {'name': 'ticket_type_id', 'label': 'Ticket', 'type': 'select',
             'options_sql': """
                SELECT tt.ticket_type_id AS id,
                       f.name || ' - ' || tt.name || ' ($' || tt.price || ')' AS label
                FROM ticket_types tt
                JOIN festivals f ON f.festival_id = tt.festival_id
                ORDER BY f.name, tt.name
             """},
            {'name': 'quantity', 'label': 'Quantity', 'type': 'number', 'step': '1'},
        ],
    },
    'users': {
        'title': 'Users',
        'table': 'users',
        'pk': 'user_id',
        'view': ['admin'],
        'edit': ['admin'],
        'list_sql': """
            SELECT u.user_id, u.name, u.email, ug.name AS role, u.created_at
            FROM users u
            JOIN user_groups ug ON ug.group_id = u.group_id
            ORDER BY u.user_id
        """,
        'fields': [
            {'name': 'name', 'label': 'Name', 'type': 'text'},
            {'name': 'email', 'label': 'Email', 'type': 'email'},
            {'name': 'password', 'label': 'Password', 'type': 'password'},
            {'name': 'group_id', 'label': 'Role', 'type': 'select',
             'options_sql': "SELECT group_id AS id, name AS label FROM user_groups ORDER BY group_id"},
        ],
    },
}


REPORTS = [
    ('Q1 - Performance schedule per festival', """
SELECT f.name AS festival_name, v.name AS venue_name,
       a.name AS artist_name, a.genre,
       p.start_time, p.end_time
FROM festivals f
JOIN venues v ON v.festival_id = f.festival_id
JOIN performances p ON p.venue_id = v.venue_id
JOIN artists a ON a.artist_id = p.artist_id
ORDER BY f.name, p.start_time
"""),
    ('Q2 - Tickets sold, revenue and average ticket price per festival', """
SELECT f.name AS festival_name,
       SUM(ts.quantity) AS tickets_sold,
       SUM(ts.quantity * tt.price) AS total_revenue,
       ROUND(AVG(tt.price)::NUMERIC, 2) AS avg_ticket_price
FROM festivals f
JOIN ticket_types tt ON tt.festival_id = f.festival_id
JOIN ticket_sales ts ON ts.ticket_type_id = tt.ticket_type_id
GROUP BY f.name
ORDER BY total_revenue DESC
"""),
    ('Q3 - Festival summary: venues, performances and equipment', """
SELECT f.festival_id, f.name, f.location,
       COUNT(DISTINCT v.venue_id) AS num_venues,
       COUNT(DISTINCT p.performance_id) AS num_performances,
       COUNT(DISTINCT e.equipment_id) AS num_equipment
FROM festivals f
LEFT JOIN venues v ON v.festival_id = f.festival_id
LEFT JOIN performances p ON p.venue_id = v.venue_id
LEFT JOIN equipment e ON e.festival_id = f.festival_id
GROUP BY f.festival_id, f.name, f.location
ORDER BY num_venues DESC
"""),
    ('Q4 - Users with their role and number of tickets bought', """
SELECT u.user_id, u.name, u.email,
       ug.name AS group_name,
       COALESCE(SUM(ts.quantity), 0) AS tickets_bought
FROM users u
JOIN user_groups ug ON ug.group_id = u.group_id
LEFT JOIN ticket_sales ts ON ts.user_id = u.user_id
GROUP BY u.user_id, u.name, u.email, ug.name
ORDER BY ug.name, u.name
"""),
    ('Q5 - Venues with no performance scheduled', """
SELECT v.venue_id, v.name AS venue_name, v.capacity, f.name AS festival_name
FROM venues v
JOIN festivals f ON f.festival_id = v.festival_id
WHERE v.venue_id NOT IN (
    SELECT DISTINCT venue_id FROM performances
)
ORDER BY v.venue_id
"""),
    ('Q6 - Last performance of each festival', """
SELECT DISTINCT ON (f.festival_id)
       f.name AS festival_name, a.name AS artist_name,
       v.name AS venue_name, p.end_time
FROM performances p
JOIN venues v ON v.venue_id = p.venue_id
JOIN festivals f ON f.festival_id = v.festival_id
JOIN artists a ON a.artist_id = p.artist_id
ORDER BY f.festival_id, p.end_time DESC
"""),
    ('Q7 - Remaining tickets and percentage sold per ticket type', """
SELECT f.name AS festival_name, tt.name AS ticket_type, tt.quantity AS total_tickets,
       COALESCE(s.sold, 0) AS sold,
       tt.quantity - COALESCE(s.sold, 0) AS remaining,
       ROUND(COALESCE(s.sold, 0) * 100.0 / tt.quantity, 1) AS percent_sold
FROM ticket_types tt
JOIN festivals f ON f.festival_id = tt.festival_id
LEFT JOIN (
    SELECT ticket_type_id, SUM(quantity) AS sold
    FROM ticket_sales
    GROUP BY ticket_type_id
) s ON s.ticket_type_id = tt.ticket_type_id
ORDER BY f.name, tt.name
"""),
    ('Function - get_festival_total_capacity', """
SELECT festival_id, name,
       get_festival_total_capacity(festival_id) AS total_capacity
FROM festivals
ORDER BY festival_id
"""),
    ('Function - count_performances_for_artist', """
SELECT artist_id, name,
       count_performances_for_artist(artist_id) AS total_performances
FROM artists
ORDER BY total_performances DESC, name
"""),
]


@app.template_filter('fmt')
def fmt(value):
    if value is None:
        return ''
    if isinstance(value, datetime):
        return value.strftime('%Y-%m-%d %H:%M')
    if isinstance(value, date):
        return value.strftime('%Y-%m-%d')
    return value


@app.template_filter('inputval')
def inputval(value, field_type):
    if value is None:
        return ''
    if isinstance(value, datetime):
        if field_type == 'datetime':
            return value.strftime('%Y-%m-%dT%H:%M')
        return value.strftime('%Y-%m-%d')
    if isinstance(value, date):
        return value.strftime('%Y-%m-%d')
    return value


ENTITY_META = {
    'festivals': ('🎪', 'Create and manage festivals'),
    'venues': ('🏟️', 'Stages and halls with capacity'),
    'performances': ('🎶', 'Schedule artists on stages'),
    'artists': ('🎤', 'Artists, genres and countries'),
    'ticket_types': ('🎟️', 'Ticket prices and quantities'),
    'ticket_sales': ('💳', 'All ticket purchases'),
    'equipment': ('🛠️', 'Sound, lights and stage gear'),
    'users': ('👥', 'Accounts and roles'),
}


def make_link(endpoint, title, icon, desc, **values):
    return {'url': url_for(endpoint, **values), 'title': title, 'icon': icon, 'desc': desc}


def entity_link(key, role):
    entity = ENTITIES[key]
    if role not in entity['view']:
        return None
    icon, desc = ENTITY_META[key]
    return make_link('entity_list', entity['title'], icon, desc, entity_key=key)


def build_groups(role):
    festival = [entity_link(k, role) for k in ['festivals', 'venues', 'performances', 'artists']]
    tickets = [entity_link(k, role) for k in ['ticket_types', 'ticket_sales']]
    operations = [entity_link('equipment', role)]
    admin = []
    if role == 'customer':
        tickets.append(make_link('buy', 'Buy Tickets', '🛒', 'Choose a ticket and buy it'))
        tickets.append(make_link('my_tickets', 'My Tickets', '🧾', 'Your purchases and totals'))
    if role in EQUIPMENT_ROLES:
        operations.append(make_link('tools', 'PL/SQL Tools', '⚙️', 'Run stored procedures'))
    if role in STAFF:
        admin.append(make_link('reports', 'Reports', '📊', 'Queries and statistics'))
    admin.append(entity_link('users', role))
    groups = [('Festival', festival), ('Tickets', tickets),
              ('Operations', operations), ('Administration', admin)]
    result = []
    for title, links in groups:
        links = [link for link in links if link]
        if links:
            result.append({'title': title, 'links': links})
    return result


@app.context_processor
def inject_navigation():
    role = session.get('role')
    return {
        'nav_groups': build_groups(role) if role else [],
        'role': role,
        'user_name': session.get('name'),
        'is_staff': role in STAFF,
        'can_use_tools': role in EQUIPMENT_ROLES,
        'is_customer': role == 'customer',
    }


@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', code=403, message='You do not have permission to open this page.'), 403


@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404, message='Page not found.'), 404


def get_entity(key, need_edit=False):
    entity = ENTITIES.get(key)
    if entity is None:
        abort(404)
    allowed = entity['edit'] if need_edit else entity['view']
    if session.get('role') not in allowed:
        abort(403)
    return entity


def load_options(entity):
    options = {}
    for f in entity['fields']:
        if f['type'] != 'select':
            continue
        if 'options_sql' in f:
            options[f['name']] = run(f['options_sql'])
        else:
            options[f['name']] = [{'id': c, 'label': c} for c in f['choices']]
    return options


def read_form(entity, creating):
    values = {}
    for f in entity['fields']:
        raw = request.form.get(f['name'], '').strip()
        if f['type'] == 'password':
            if raw:
                if len(raw) < 6:
                    return None, 'Password must be at least 6 characters.'
                values[f['name']] = bcrypt.hashpw(raw.encode(), bcrypt.gensalt()).decode()
            elif creating:
                return None, f['label'] + ' is required.'
            continue
        if raw == '':
            if f.get('required', True):
                return None, f['label'] + ' is required.'
            values[f['name']] = None
        else:
            values[f['name']] = raw
    return values, None


def render_form(key, entity, data, mode):
    try:
        options = load_options(entity)
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
        options = {}
    return render_template('form.html', key=key, entity=entity, data=data,
                           options=options, mode=mode)


@app.route('/')
@login_required()
def home():
    stats = {}
    try:
        stats = run("""
            SELECT (SELECT COUNT(*) FROM festivals) AS festivals,
                   (SELECT COUNT(*) FROM artists) AS artists,
                   (SELECT COUNT(*) FROM performances) AS performances,
                   (SELECT COALESCE(SUM(quantity), 0) FROM ticket_sales) AS tickets_sold
        """)[0]
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return render_template('home.html', stats=stats)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        rows = []
        try:
            rows = run("""
                SELECT u.user_id, u.name, u.password, ug.name AS role
                FROM users u
                JOIN user_groups ug ON ug.group_id = u.group_id
                WHERE lower(u.email) = lower(%s)
            """, (email,))
        except psycopg2.Error as e:
            flash(error_text(e), 'error')
            return render_template('login.html')
        valid = False
        if rows:
            try:
                valid = bcrypt.checkpw(password.encode(), rows[0]['password'].encode())
            except ValueError:
                valid = False
        if valid:
            session.clear()
            session['user_id'] = rows[0]['user_id']
            session['name'] = rows[0]['name']
            session['role'] = rows[0]['role']
            return redirect(url_for('home'))
        flash('Wrong email or password.', 'error')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not name or not email or len(password) < 6:
            flash('Fill all fields. Password must be at least 6 characters.', 'error')
            return render_template('register.html')
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        try:
            run("""
                INSERT INTO users (name, email, password, group_id)
                VALUES (%s, %s, %s, (SELECT group_id FROM user_groups WHERE name = 'customer'))
            """, (name, email, hashed), fetch=False)
        except psycopg2.Error as e:
            flash(error_text(e), 'error')
            return render_template('register.html')
        flash('Account created. You can log in now.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/<entity_key>')
@login_required()
def entity_list(entity_key):
    entity = get_entity(entity_key)
    rows = []
    try:
        rows = run(entity['list_sql'])
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    can_edit = session['role'] in entity['edit']
    return render_template('list.html', key=entity_key, entity=entity,
                           rows=rows, can_edit=can_edit)


@app.route('/<entity_key>/new', methods=['GET', 'POST'])
@login_required()
def entity_new(entity_key):
    entity = get_entity(entity_key, need_edit=True)
    if request.method == 'POST':
        values, error = read_form(entity, creating=True)
        if error:
            flash(error, 'error')
        else:
            columns = list(values.keys())
            sql = 'INSERT INTO {} ({}) VALUES ({})'.format(
                entity['table'], ', '.join(columns), ', '.join(['%s'] * len(columns)))
            try:
                run(sql, list(values.values()), fetch=False)
                flash('Record added successfully.', 'success')
                return redirect(url_for('entity_list', entity_key=entity_key))
            except psycopg2.Error as e:
                flash(error_text(e), 'error')
        return render_form(entity_key, entity, request.form, 'Add')
    return render_form(entity_key, entity, {}, 'Add')


@app.route('/<entity_key>/<int:pk>/edit', methods=['GET', 'POST'])
@login_required()
def entity_edit(entity_key, pk):
    entity = get_entity(entity_key, need_edit=True)
    rows = run('SELECT * FROM {} WHERE {} = %s'.format(entity['table'], entity['pk']), (pk,))
    if not rows:
        abort(404)
    if request.method == 'POST':
        values, error = read_form(entity, creating=False)
        if error:
            flash(error, 'error')
        else:
            assignments = ', '.join('{} = %s'.format(c) for c in values)
            sql = 'UPDATE {} SET {} WHERE {} = %s'.format(entity['table'], assignments, entity['pk'])
            try:
                run(sql, list(values.values()) + [pk], fetch=False)
                flash('Record updated successfully.', 'success')
                return redirect(url_for('entity_list', entity_key=entity_key))
            except psycopg2.Error as e:
                flash(error_text(e), 'error')
        return render_form(entity_key, entity, request.form, 'Edit')
    return render_form(entity_key, entity, rows[0], 'Edit')


@app.route('/<entity_key>/<int:pk>/delete', methods=['POST'])
@login_required()
def entity_delete(entity_key, pk):
    entity = get_entity(entity_key, need_edit=True)
    if entity_key == 'users' and pk == session['user_id']:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('entity_list', entity_key=entity_key))
    try:
        run('DELETE FROM {} WHERE {} = %s'.format(entity['table'], entity['pk']), (pk,), fetch=False)
        flash('Record deleted.', 'success')
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return redirect(url_for('entity_list', entity_key=entity_key))


@app.route('/reports')
@login_required(STAFF)
def reports():
    results = []
    for title, sql in REPORTS:
        try:
            columns, rows = run_table(sql)
            results.append({'title': title, 'sql': sql.strip(), 'columns': columns, 'rows': rows})
        except psycopg2.Error as e:
            results.append({'title': title, 'sql': sql.strip(), 'columns': [], 'rows': [],
                            'error': error_text(e)})
    return render_template('reports.html', results=results)


@app.route('/tools')
@login_required(EQUIPMENT_ROLES)
def tools():
    venues = artists = equipment = []
    try:
        venues = run("""
            SELECT v.venue_id AS id, f.name || ' - ' || v.name AS label
            FROM venues v JOIN festivals f ON f.festival_id = v.festival_id
            ORDER BY f.name, v.name
        """)
        artists = run("SELECT artist_id AS id, name AS label FROM artists ORDER BY name")
        equipment = run("SELECT equipment_id AS id, name || ' (' || status || ')' AS label FROM equipment ORDER BY name")
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return render_template('tools.html', venues=venues, artists=artists,
                           equipment=equipment, statuses=EQUIPMENT_STATUSES)


@app.route('/tools/add-performance', methods=['POST'])
@login_required(STAFF)
def tool_add_performance():
    try:
        run("CALL add_performance(%s::int, %s::int, %s::timestamp, %s::timestamp)",
            (request.form.get('venue_id'), request.form.get('artist_id'),
             request.form.get('start_time'), request.form.get('end_time')), fetch=False)
        flash('Procedure add_performance executed: performance added.', 'success')
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return redirect(url_for('tools'))


@app.route('/tools/equipment-status', methods=['POST'])
@login_required(EQUIPMENT_ROLES)
def tool_equipment_status():
    try:
        run("CALL update_equipment_status(%s::int, %s::varchar)",
            (request.form.get('equipment_id'), request.form.get('status')), fetch=False)
        flash('Procedure update_equipment_status executed.', 'success')
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return redirect(url_for('tools'))


@app.route('/buy', methods=['GET', 'POST'])
@login_required(['customer'])
def buy():
    if request.method == 'POST':
        try:
            run("INSERT INTO ticket_sales (quantity, ticket_type_id, user_id) VALUES (%s, %s, %s)",
                (request.form.get('quantity'), request.form.get('ticket_type_id'),
                 session['user_id']), fetch=False)
            flash('Tickets purchased successfully.', 'success')
            return redirect(url_for('my_tickets'))
        except psycopg2.Error as e:
            flash(error_text(e), 'error')
    types = []
    try:
        types = run("""
            SELECT tt.ticket_type_id AS id,
                   f.name || ' - ' || tt.name || ' - $' || tt.price || ' ('
                   || (tt.quantity - COALESCE((SELECT SUM(s.quantity) FROM ticket_sales s
                                               WHERE s.ticket_type_id = tt.ticket_type_id), 0))
                   || ' left)' AS label
            FROM ticket_types tt
            JOIN festivals f ON f.festival_id = tt.festival_id
            ORDER BY f.name, tt.name
        """)
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return render_template('buy.html', types=types)


@app.route('/my-tickets')
@login_required(['customer'])
def my_tickets():
    rows = []
    try:
        rows = run("""
            SELECT ts.sale_id, f.name AS festival, tt.name AS ticket_type,
                   ts.quantity, tt.price, ts.quantity * tt.price AS total, ts.sale_date
            FROM ticket_sales ts
            JOIN ticket_types tt ON tt.ticket_type_id = ts.ticket_type_id
            JOIN festivals f ON f.festival_id = tt.festival_id
            WHERE ts.user_id = %s
            ORDER BY ts.sale_date DESC
        """, (session['user_id'],))
    except psycopg2.Error as e:
        flash(error_text(e), 'error')
    return render_template('my_tickets.html', rows=rows)


if __name__ == '__main__':
    app.run(debug=True)
