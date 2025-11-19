"""
lostandfound_full.py
Full role-based Flask + Tailwind Lost & Found app (single-file).

Run:
    pip install flask mysql-connector-python
    python lostandfound_full.py

Open:
    http://127.0.0.1:5000
"""

from flask import (
    Flask, render_template_string, request, redirect, url_for, flash, session, abort
)
import mysql.connector
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-me-for-prod"

# -------------------- DB CONFIG: update for your MySQL -------------------- #
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Simi2005@",  # change if needed
    "database": "LostandFound",
    "raise_on_warnings": True,
}


def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


# -------------------- Base templates (string-based for single-file) -------------------- #
BASE_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Lost & Found — Dashboard</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-800 min-h-screen">
  <nav class="bg-white shadow-sm">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-16 items-center">
        <div class="flex items-center space-x-4">
          <a href="/" class="text-xl font-semibold text-sky-600">Lost&Found</a>
          {% if session.user %}
            <span class="px-2 py-1 text-sm bg-sky-50 text-sky-700 rounded">
              {{ session.user.FName }} {{ session.user.LName }} ({{ session.user.Role }})
            </span>
          {% endif %}
        </div>
        <div class="flex items-center space-x-3">
          {% if session.user %}
            <a href="/dashboard" class="text-sm px-3 py-2 rounded hover:bg-slate-100">Dashboard</a>
            <a href="/logout" class="text-sm px-3 py-2 bg-red-500 text-white rounded">Logout</a>
          {% else %}
            <a href="/" class="text-sm px-3 py-2 bg-sky-500 text-white rounded">Login</a>
          {% endif %}
        </div>
      </div>
    </div>
  </nav>

  <div class="max-w-7xl mx-auto p-6">
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <div class="space-y-2 mb-4">
          {% for m in messages %}
          <div class="p-3 bg-amber-50 border-l-4 border-amber-300">{{ m }}</div>
          {% endfor %}
        </div>
      {% endif %}
    {% endwith %}

    {{ body | safe }}
  </div>
</body>
</html>
"""

# Reusable small table template
TABLE_HTML = """
<div class="overflow-x-auto">
  <table class="min-w-full divide-y divide-slate-200">
    <thead class="bg-slate-50">
      <tr>
        {% for c in cols %}
        <th class="px-4 py-2 text-left text-sm text-slate-600">{{ c }}</th>
        {% endfor %}
        {% if actions %}
        <th class="px-4 py-2 text-left text-sm text-slate-600">Actions</th>
        {% endif %}
      </tr>
    </thead>
    <tbody class="bg-white divide-y divide-slate-100">
      {% for row in rows %}
      <tr>
        {% for c in cols %}
        <td class="px-4 py-2 text-sm text-slate-700">{{ row[c] }}</td>
        {% endfor %}
        {% if actions %}
        <td class="px-4 py-2 text-sm">
          {% for a in actions %}
            {{ a(row) | safe }}
          {% endfor %}
        </td>
        {% endif %}
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>
"""

# -------------------- Helper renderers -------------------- #
def render_rows(rows, actions=None):
    if not rows:
        return '<p class="text-slate-500">No data available.</p>'
    cols = list(rows[0].keys())
    # actions: list of callables that accept row and return HTML anchor/button
    return render_template_string(TABLE_HTML, cols=cols, rows=rows, actions=actions or [])


# -------------------- PUBLIC: Login / Index -------------------- #
LOGIN_PAGE = """
<div class="grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
  <div class="p-8 bg-white rounded-lg shadow">
    <h2 class="text-2xl font-bold mb-4 text-slate-700">Welcome to Lost&Found</h2>
    <p class="mb-6 text-sm text-slate-500">Login with an email present in the <code>Person</code> table.</p>
    <form method="post" action="/login" class="space-y-4">
      <div>
        <label class="block text-sm text-slate-600">Email</label>
        <input name="email" type="email" required class="mt-1 block w-full rounded-md border-gray-200 shadow-sm" />
      </div>
      <div>
        <button type="submit" class="w-full bg-sky-600 text-white px-4 py-2 rounded">Login</button>
      </div>
    </form>
  </div>

  <div class="p-8">
    <div class="bg-gradient-to-br from-sky-50 to-white rounded-lg p-6 shadow-inner">
      <h3 class="font-semibold text-slate-700">Demo tips</h3>
      <ul class="list-disc pl-5 text-sm text-slate-600 mt-3 space-y-1">
        <li>Admin has full CRUD on Person / Item / Report + Claim management.</li>
        <li>Staff can add Found records and approve pending claims.</li>
        <li>Student sees their found records and can file claims.</li>
        <li>Visitor can file reports and view departments.</li>
      </ul>
    </div>
  </div>
</div>
"""

@app.route("/")
def index():
    return render_template_string(BASE_HTML, body=LOGIN_PAGE)


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip()
    if not email:
        flash("Email required")
        return redirect(url_for("index"))

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM Person WHERE Email=%s", (email,))
        row = cur.fetchone()
    except Exception as e:
        flash(f"DB error: {e}")
        row = None
    finally:
        cur.close()
        conn.close()

    if not row:
        flash("Email not found in Person table.")
        return redirect(url_for("index"))

    session["user"] = row
    flash(f"Welcome {row['FName']} ({row['Role']})")
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out")
    return redirect(url_for("index"))


# -------------------- DASHBOARD (role-aware) -------------------- #
DASHBOARD_PAGE = """
<div class="grid grid-cols-1 lg:grid-cols-4 gap-6">
  <div class="lg:col-span-1 bg-white p-4 rounded-lg shadow">
    <h4 class="text-lg font-semibold">Actions</h4>
    <div class="mt-4 space-y-2 text-sm">
      <!-- Common -->
      <a href="/persons" class="block px-3 py-2 rounded hover:bg-slate-50">Show Persons</a>
      <a href="/items" class="block px-3 py-2 rounded hover:bg-slate-50">Show Items</a>
      <a href="/claims" class="block px-3 py-2 rounded hover:bg-slate-50">Show Claims</a>
      <a href="/unclaimed" class="block px-3 py-2 rounded hover:bg-slate-50">Unclaimed Items</a>
      <a href="/found_by_date" class="block px-3 py-2 rounded hover:bg-slate-50">Found Items by Date</a>
      <a href="/found_count" class="block px-3 py-2 rounded hover:bg-slate-50">Found Count (person)</a>

    {% if session.user.Role.lower() == 'admin' %}
    <hr class="my-3"/>
    <h5 class="font-medium mb-2">Admin Controls</h5>

    <!-- Person Management -->
    <div class="ml-2 border-l-2 border-slate-200 pl-3 mb-3">
        <p class="text-xs uppercase text-slate-500 mb-1">Persons</p>
        <a href="/admin/persons" class="block px-3 py-1 rounded hover:bg-slate-50">View / Edit Persons</a>
        <a href="/admin/persons/add" class="block px-3 py-1 rounded hover:bg-green-50 text-green-700">➕ Add Person</a>
    </div>

    <!-- Item Management -->
    <div class="ml-2 border-l-2 border-slate-200 pl-3 mb-3">
        <p class="text-xs uppercase text-slate-500 mb-1">Items</p>
        <a href="/admin/items" class="block px-3 py-1 rounded hover:bg-slate-50">View / Edit Items</a>
        <a href="/admin/items/add" class="block px-3 py-1 rounded hover:bg-green-50 text-green-700">➕ Add Item</a>
    </div>

    <!-- Reports -->
    <div class="ml-2 border-l-2 border-slate-200 pl-3 mb-3">
        <p class="text-xs uppercase text-slate-500 mb-1">Reports</p>
        <a href="/admin/reports" class="block px-3 py-1 rounded hover:bg-slate-50">View Reports</a>
        <a href="/admin/reports/add" class="block px-3 py-1 rounded hover:bg-green-50 text-green-700">➕ Add Report</a>
    </div>

    <!-- Claims -->
    <div class="ml-2 border-l-2 border-slate-200 pl-3">
        <p class="text-xs uppercase text-slate-500 mb-1">Claims</p>
        <a href="/admin/claims" class="block px-3 py-1 rounded hover:bg-slate-50">Manage Claims</a>
    </div>
    {% elif session.user.Role.lower() == 'staff' %}

        <hr class="my-3"/>
        <h5 class="font-medium">Staff</h5>
        <a href="/staff/add_found" class="block px-3 py-2 rounded bg-slate-100">Add Found Record</a>
        <a href="/staff/pending" class="block px-3 py-2 rounded bg-slate-100">Approve Pending</a>
      {% elif session.user.Role.lower() == 'student' %}
        <hr class="my-3"/>
        <h5 class="font-medium">Student</h5>
        <a href="/student/my_found" class="block px-3 py-2 rounded bg-slate-100">My Found Items</a>
        <a href="/student/file_claim" class="block px-3 py-2 rounded bg-slate-100">File Claim</a>
      {% else %}
        <hr class="my-3"/>
        <h5 class="font-medium">Visitor</h5>
        <a href="/visitor/report" class="block px-3 py-2 rounded bg-slate-100">File Report</a>
        <a href="/depts" class="block px-3 py-2 rounded bg-slate-100">Departments</a>
      {% endif %}
    </div>
  </div>

  <div class="lg:col-span-3 bg-white p-4 rounded-lg shadow">
    <h3 class="text-xl font-semibold mb-4">Dashboard</h3>
    <div id="content">
      {{ content | safe }}
    </div>
  </div>
</div>
"""

@app.route("/dashboard")
def dashboard():
    user = session.get("user")
    if not user:
        return redirect(url_for("index"))
    intro = f"<p class='text-slate-500'>Logged in as <strong>{user['FName']} {user['LName']}</strong> ({user['Role']}). Choose an action.</p>"
    body = render_template_string(DASHBOARD_PAGE, content=intro)
    return render_template_string(BASE_HTML, body=body)


# -------------------- Generic lists: persons/items/claims -------------------- #
@app.route("/persons")
def persons():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Person_ID, FName, MName, LName, Email, Phone, DOB, Role FROM Person")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    # admin actions: edit/delete links shown on admin management pages only
    content = render_rows(rows)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/items")
def items():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Item_ID, Name, Category, Stores, Date_Registered, Location_ID FROM Item")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    content = render_rows(rows)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/claims")
def claims():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Claim_ID, Item_ID, Date, Status, Handed_To FROM Claim")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    content = render_rows(rows)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


# -------------------- Stored procedures / functions -------------------- #
@app.route("/unclaimed")
def unclaimed():
    """Calls stored procedure Get_Unclaimed_Items"""
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.callproc("Get_Unclaimed_Items")
        output = []
        for result in cur.stored_results():
            rows = result.fetchall()
            cols = result.column_names
            dicts = [dict(zip(cols, r)) for r in rows]
            output = dicts
            break
    except Exception as e:
        flash(f"Error calling proc: {e}")
        output = []
    finally:
        cur.close()
        conn.close()
    content = render_rows(output)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/found_by_date", methods=["GET", "POST"])
def found_by_date():
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <div>
            <label class="text-sm">Start (YYYY-MM-DD)</label>
            <input name="start" required class="block rounded border-gray-200" />
          </div>
          <div>
            <label class="text-sm">End (YYYY-MM-DD)</label>
            <input name="end" required class="block rounded border-gray-200" />
          </div>
          <div><button class="px-3 py-1 bg-sky-600 text-white rounded">Run</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    start = request.form.get("start")
    end = request.form.get("end")
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.callproc("Get_Found_Items_By_DateRange", (start, end))
        out = []
        for result in cur.stored_results():
            rows = result.fetchall()
            cols = result.column_names
            out = [dict(zip(cols, r)) for r in rows]
            break
    except Exception as e:
        flash(f"Error: {e}")
        out = []
    finally:
        cur.close()
        conn.close()
    content = render_rows(out)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/found_count", methods=["GET", "POST"])
def found_count():
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <div>
            <label class="text-sm">Person ID</label>
            <input name="pid" required class="block rounded border-gray-200" />
          </div>
          <div><button class="px-3 py-1 bg-sky-600 text-white rounded">Get Count</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    pid = request.form.get("pid")
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Get_Found_Count(%s) AS cnt", (pid,))
        row = cur.fetchone()
        cnt = row["cnt"] if row else 0
    except Exception as e:
        flash(f"Error: {e}")
        cnt = "N/A"
    finally:
        cur.close()
        conn.close()
    content = f"<p class='text-lg'>Person {pid} has found <strong>{cnt}</strong> items.</p>"
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


# -------------------- ADMIN: manage persons/items/reports/claims -------------------- #
def require_role(role):
    user = session.get("user")
    if not user or user.get("Role", "").lower() != role:
        flash(f"{role.capitalize()} only")
        return False
    return True


# Admin persons
@app.route("/admin/persons")
def admin_persons():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Person_ID, FName, MName, LName, Email, Phone, DOB, Role FROM Person")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    def actions(row):
        eid = row['Person_ID']
        return f'<a class="text-sky-600 mr-2" href="/admin/persons/edit/{eid}">Edit</a>' \
               f'<a class="text-red-600" href="/admin/persons/delete/{eid}" onclick="return confirm(\'Delete?\')">Delete</a>'
    content = render_rows(rows, actions=[lambda r: actions(r)])
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/admin/persons/add", methods=["GET", "POST"])
def admin_persons_add():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="FName" placeholder="First name" required class="block rounded border-gray-200" />
          <input name="MName" placeholder="Middle name" class="block rounded border-gray-200" />
          <input name="LName" placeholder="Last name" required class="block rounded border-gray-200" />
          <input name="Email" placeholder="Email" required class="block rounded border-gray-200" />
          <input name="Phone" placeholder="Phone" class="block rounded border-gray-200" />
          <input name="DOB" placeholder="YYYY-MM-DD" class="block rounded border-gray-200" />
          <input name="Role" placeholder="Role (Student/Staff/Admin/Visitor)" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-green-600 text-white rounded">Create Person</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    # POST
    data = {k: request.form.get(k) for k in ("FName","MName","LName","Email","Phone","DOB","Role")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO Person (FName, MName, LName, Email, Phone, DOB, Role) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (data["FName"], data["MName"] or "", data["LName"], data["Email"], data["Phone"] or None, data["DOB"], data["Role"] or "Visitor")
        )
        conn.commit()
        flash("Person added")
        return redirect(url_for("admin_persons"))
    except Exception as e:
        flash(f"Error adding person: {e}")
        return redirect(url_for("admin_persons_add"))
    finally:
        cur.close()
        conn.close()


@app.route("/admin/persons/edit/<int:pid>", methods=["GET","POST"])
def admin_persons_edit(pid):
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM Person WHERE Person_ID=%s", (pid,))
        row = cur.fetchone()
        if not row:
            flash("Person not found")
            return redirect(url_for("admin_persons"))
    finally:
        cur.close()
        conn.close()

    if request.method == "GET":
        form = f"""
        <form method="post" class="space-y-3">
          <input name="FName" value="{row['FName']}" class="block rounded border-gray-200" />
          <input name="MName" value="{row['MName']}" class="block rounded border-gray-200" />
          <input name="LName" value="{row['LName']}" class="block rounded border-gray-200" />
          <input name="Email" value="{row['Email']}" class="block rounded border-gray-200" />
          <input name="Phone" value="{row['Phone'] or ''}" class="block rounded border-gray-200" />
          <input name="DOB" value="{row['DOB']}" class="block rounded border-gray-200" />
          <input name="Role" value="{row['Role']}" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-amber-600 text-white rounded">Update Person</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)

    # POST update
    data = {k: request.form.get(k) for k in ("FName","MName","LName","Email","Phone","DOB","Role")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE Person SET FName=%s, MName=%s, LName=%s, Email=%s, Phone=%s, DOB=%s, Role=%s WHERE Person_ID=%s",
            (data["FName"], data["MName"] or "", data["LName"], data["Email"], data["Phone"] or None, data["DOB"], data["Role"] or "Visitor", pid)
        )
        conn.commit()
        flash("Person updated")
        return redirect(url_for("admin_persons"))
    except Exception as e:
        flash(f"Error: {e}")
        return redirect(url_for("admin_persons_edit", pid=pid))
    finally:
        cur.close()
        conn.close()


@app.route("/admin/persons/delete/<int:pid>")
def admin_persons_delete(pid):
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM Person WHERE Person_ID=%s", (pid,))
        conn.commit()
        flash("Person deleted")
    except Exception as e:
        flash(f"Error deleting: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("admin_persons"))


# Admin items - list/add/edit/delete
@app.route("/admin/items")
def admin_items():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Item_ID, Name, Description, Category, Stores, Photo, Date_Registered, Location_ID FROM Item")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    def actions(r):
        iid = r['Item_ID']
        return f'<a class="text-sky-600 mr-2" href="/admin/items/edit/{iid}">Edit</a>' \
               f'<a class="text-red-600" href="/admin/items/delete/{iid}" onclick="return confirm(\'Delete?\')">Delete</a>'
    content = render_rows(rows, actions=[lambda r: actions(r)])
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/admin/items/add", methods=["GET","POST"])
def admin_items_add():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="Name" placeholder="Name" required class="block rounded border-gray-200" />
          <input name="Description" placeholder="Description" class="block rounded border-gray-200" />
          <input name="Category" placeholder="Category" class="block rounded border-gray-200" />
          <input name="Stores" placeholder="Stores" class="block rounded border-gray-200" />
          <input name="Photo" placeholder="Photo filename" class="block rounded border-gray-200" />
          <input name="Date_Registered" placeholder="YYYY-MM-DD" class="block rounded border-gray-200" />
          <input name="Location_ID" placeholder="Location ID" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-green-600 text-white rounded">Create Item</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    data = {k: request.form.get(k) for k in ("Name","Description","Category","Stores","Photo","Date_Registered","Location_ID")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO Item (Name, Description, Category, Stores, Photo, Date_Registered, Location_ID) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (data["Name"], data["Description"], data["Category"], data["Stores"], data["Photo"], data["Date_Registered"] or datetime.today().strftime("%Y-%m-%d"), data["Location_ID"])
        )
        conn.commit()
        flash("Item added")
        return redirect(url_for("admin_items"))
    except Exception as e:
        flash(f"Error: {e}")
        return redirect(url_for("admin_items_add"))
    finally:
        cur.close()
        conn.close()


@app.route("/admin/items/edit/<int:iid>", methods=["GET","POST"])
def admin_items_edit(iid):
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM Item WHERE Item_ID=%s", (iid,))
        row = cur.fetchone()
        if not row:
            flash("Item not found")
            return redirect(url_for("admin_items"))
    finally:
        cur.close()
        conn.close()
    if request.method == "GET":
        form = f"""
        <form method="post" class="space-y-3">
          <input name="Name" value="{row['Name']}" class="block rounded border-gray-200" />
          <input name="Description" value="{row['Description'] or ''}" class="block rounded border-gray-200" />
          <input name="Category" value="{row['Category']}" class="block rounded border-gray-200" />
          <input name="Stores" value="{row['Stores'] or ''}" class="block rounded border-gray-200" />
          <input name="Photo" value="{row['Photo'] or ''}" class="block rounded border-gray-200" />
          <input name="Date_Registered" value="{row['Date_Registered']}" class="block rounded border-gray-200" />
          <input name="Location_ID" value="{row['Location_ID']}" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-amber-600 text-white rounded">Update Item</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    data = {k: request.form.get(k) for k in ("Name","Description","Category","Stores","Photo","Date_Registered","Location_ID")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE Item SET Name=%s, Description=%s, Category=%s, Stores=%s, Photo=%s, Date_Registered=%s, Location_ID=%s WHERE Item_ID=%s",
            (data["Name"], data["Description"], data["Category"], data["Stores"], data["Photo"], data["Date_Registered"], data["Location_ID"], iid)
        )
        conn.commit()
        flash("Item updated")
        return redirect(url_for("admin_items"))
    except Exception as e:
        flash(f"Error: {e}")
        return redirect(url_for("admin_items_edit", iid=iid))
    finally:
        cur.close()
        conn.close()


@app.route("/admin/items/delete/<int:iid>")
def admin_items_delete(iid):
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM Item WHERE Item_ID=%s", (iid,))
        conn.commit()
        flash("Item deleted")
    except Exception as e:
        flash(f"Error deleting: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("admin_items"))


# Admin reports (list/add/delete)
@app.route("/admin/reports")
def admin_reports():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT r.Report_ID, r.Report_Date, r.Found_ID, r.Dept_ID FROM Report r")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    def actions(r):
        rid = r['Report_ID']
        return f'<a class="text-red-600" href="/admin/reports/delete/{rid}" onclick="return confirm(\'Delete?\')">Delete</a>'
    content = render_rows(rows, actions=[lambda r: actions(r)])
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/admin/reports/add", methods=["GET","POST"])
def admin_reports_add():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="Report_Date" placeholder="YYYY-MM-DD" class="block rounded border-gray-200" />
          <input name="Found_ID" placeholder="Found ID" class="block rounded border-gray-200" />
          <input name="Dept_ID" placeholder="Dept ID" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-green-600 text-white rounded">Create Report</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    data = {k: request.form.get(k) for k in ("Report_Date","Found_ID","Dept_ID")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO Report (Report_Date, Found_ID, Dept_ID) VALUES (%s,%s,%s)", (data['Report_Date'] or datetime.today().strftime("%Y-%m-%d"), data['Found_ID'], data['Dept_ID']))
        conn.commit()
        flash("Report added")
        return redirect(url_for("admin_reports"))
    except Exception as e:
        flash(f"Error: {e}")
        return redirect(url_for("admin_reports_add"))
    finally:
        cur.close()
        conn.close()


@app.route("/admin/reports/delete/<int:rid>")
def admin_reports_delete(rid):
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM Report WHERE Report_ID=%s", (rid,))
        conn.commit()
        flash("Report deleted")
    except Exception as e:
        flash(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("admin_reports"))


# Admin claim management: view and update status
@app.route("/admin/claims", methods=["GET", "POST"])
def admin_claims():
    if not require_role("admin"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Claim_ID, Item_ID, Date, Status, Handed_To FROM Claim")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    if request.method == "POST":
        cid = request.form.get("Claim_ID")
        new_status = request.form.get("Status")
        handed_to = request.form.get("Handed_To") or None
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("UPDATE Claim SET Status=%s, Handed_To=%s WHERE Claim_ID=%s", (new_status, handed_to, cid))
            conn.commit()
            flash("Claim updated")
        except Exception as e:
            flash(f"Error updating claim: {e}")
        finally:
            cur.close()
            conn.close()
        return redirect(url_for("admin_claims"))
    # GET shows table and a small form below for updates
    def actions(r):
        return f'<a class="text-sky-600" href="/admin/claims/edit/{r["Claim_ID"]}">Edit</a>'
    content = render_rows(rows, actions=[lambda r: actions(r)]) + """
    <div class="mt-4">
      <h4 class="font-medium mb-2">Quick update</h4>
      <form method="post" class="space-y-2">
        <input name="Claim_ID" placeholder="Claim ID" class="block rounded border-gray-200" />
        <input name="Status" placeholder="Pending/Approved/Rejected" class="block rounded border-gray-200" />
        <input name="Handed_To" placeholder="Handed To (optional)" class="block rounded border-gray-200" />
        <div><button class="px-3 py-1 bg-amber-600 text-white rounded">Update</button></div>
      </form>
    </div>
    """
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


# -------------------- STAFF: add found record & approve pending -------------------- #
@app.route("/staff/add_found", methods=["GET","POST"])
def staff_add_found():
    if not require_role("staff"):
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="Person_ID" placeholder="Person ID" class="block rounded border-gray-200" />
          <input name="Item_ID" placeholder="Item ID" class="block rounded border-gray-200" />
          <input name="Claim_Duration" placeholder="Claim duration (days)" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-green-600 text-white rounded">Add Found Record</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    data = {k: request.form.get(k) for k in ("Person_ID","Item_ID","Claim_Duration")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO Found_Record (Person_ID, FoundDate, Claim_Duration, Item_ID) VALUES (%s,%s,%s,%s)",
                    (data['Person_ID'], datetime.today().strftime("%Y-%m-%d"), data['Claim_Duration'] or 30, data['Item_ID']))
        conn.commit()
        flash("Found record added. Triggers may auto-approve pending claims.")
    except Exception as e:
        flash(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("dashboard"))


@app.route("/staff/pending")
def staff_pending():
    if not require_role("staff"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Claim_ID, Item_ID, Date, Status FROM Claim WHERE Status='Pending'")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    def actions(r):
        return f'<a class="text-green-600 mr-2" href="/staff/approve/{r["Claim_ID"]}">Approve</a>' \
               f'<a class="text-red-600" href="/staff/reject/{r["Claim_ID"]}">Reject</a>'
    content = render_rows(rows, actions=[lambda r: actions(r)])
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/staff/approve/<int:cid>")
def staff_approve(cid):
    if not require_role("staff"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE Claim SET Status='Approved' WHERE Claim_ID=%s", (cid,))
        conn.commit()
        flash("Claim approved")
    except Exception as e:
        flash(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("staff_pending"))


@app.route("/staff/reject/<int:cid>")
def staff_reject(cid):
    if not require_role("staff"):
        return redirect(url_for("dashboard"))
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE Claim SET Status='Rejected' WHERE Claim_ID=%s", (cid,))
        conn.commit()
        flash("Claim rejected")
    except Exception as e:
        flash(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("staff_pending"))


# -------------------- STUDENT: view own found & file claim -------------------- #
@app.route("/student/my_found")
def student_my_found():
    if not require_role("student"):
        return redirect(url_for("dashboard"))
    pid = session['user']['Person_ID']
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT f.Found_ID, i.Item_ID, i.Name, i.Category, f.FoundDate, f.Claim_Duration "
            "FROM Found_Record f JOIN Item i ON f.Item_ID = i.Item_ID WHERE f.Person_ID = %s", (pid,)
        )
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    content = render_rows(rows)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


@app.route("/student/file_claim", methods=["GET","POST"])
def student_file_claim():
    if not require_role("student"):
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="Item_ID" placeholder="Item ID to claim" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-sky-600 text-white rounded">File Claim</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    item_id = request.form.get("Item_ID")
    today = datetime.today().strftime("%Y-%m-%d")
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO Claim (Item_ID, Date, Status, Handed_To) VALUES (%s,%s,%s,%s)",
                    (item_id, today, 'Pending', None))
        conn.commit()
        flash("Claim filed (Pending)")
    except Exception as e:
        flash(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("dashboard"))


# -------------------- VISITOR: file report & view departments -------------------- #
@app.route("/visitor/report", methods=["GET","POST"])
def visitor_report():
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="Found_ID" placeholder="Found ID" class="block rounded border-gray-200" />
          <input name="Dept_ID" placeholder="Dept ID" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-sky-600 text-white rounded">Submit Report</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    data = {k: request.form.get(k) for k in ("Found_ID","Dept_ID")}
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO Report (Report_Date, Found_ID, Dept_ID) VALUES (%s,%s,%s)",
                    (datetime.today().strftime("%Y-%m-%d"), data['Found_ID'], data['Dept_ID']))
        conn.commit()
        flash("Report submitted")
    except Exception as e:
        flash(f"Error: {e}")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("dashboard"))


@app.route("/depts")
def depts():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Dept_ID, Dept_Name, Office_Location, Contact FROM LostFoundDept")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    content = render_rows(rows)
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


# -------------------- Misc / remaining days -------------------- #
@app.route("/remaining_days", methods=["GET","POST"])
def remaining_days():
    if request.method == "GET":
        form = """
        <form method="post" class="space-y-3">
          <input name="Found_ID" placeholder="Found ID" class="block rounded border-gray-200" />
          <div><button class="px-3 py-1 bg-sky-600 text-white rounded">Check Remaining</button></div>
        </form>
        """
        body = render_template_string(DASHBOARD_PAGE, content=form)
        return render_template_string(BASE_HTML, body=body)
    fid = request.form.get("Found_ID")
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT Get_Remaining_Days(%s) AS remaining", (fid,))
        row = cur.fetchone()
        remaining = row['remaining'] if row else None
    except Exception as e:
        flash(f"Error: {e}")
        remaining = None
    finally:
        cur.close()
        conn.close()
    content = f"<p>Remaining days: <strong>{remaining}</strong></p>"
    body = render_template_string(DASHBOARD_PAGE, content=content)
    return render_template_string(BASE_HTML, body=body)


# -------------------- Run -------------------- #
if __name__ == "__main__":
    # debug=True is helpful while testing locally
    app.run(debug=True, port=5000)
