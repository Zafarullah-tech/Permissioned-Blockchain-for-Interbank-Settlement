"""
Improved Flask Web App with Authentication & Authorization
Complete permissioned blockchain with role-based access control
"""

from flask import Flask, render_template_string, request, jsonify, redirect, url_for, session, flash
from network import AuthenticatedNetwork
import os

app = Flask(__name__)
app.secret_key = 'blockchain_secure_key_2024_permissioned'

# Global network instance
network = AuthenticatedNetwork()

# Check if authority is already registered
authority_exists = network.authority_node is not None


# ========== HTML TEMPLATES ==========

BASE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Permissioned Blockchain - Interbank Settlement</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            padding: 30px;
        }
        header {
            text-align: center;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
            margin-bottom: 30px;
        }
        h1 { color: #667eea; margin-bottom: 10px; }
        .subtitle { color: #666; font-size: 14px; }
        .user-info {
            background: #f0f0f0;
            padding: 15px;
            border-radius: 10px;
            margin: 20px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .user-badge {
            display: inline-block;
            padding: 8px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 14px;
        }
        .badge-authority {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
        }
        .badge-bank {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
        }
        nav {
            display: flex;
            gap: 15px;
            justify-content: center;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }
        nav a {
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            transition: background 0.3s;
        }
        nav a:hover { background: #764ba2; }
        nav a.active { background: #764ba2; }
        .content { min-height: 400px; }
        .alert {
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 5px;
            font-weight: bold;
        }
        .alert-success { background: #d4edda; color: #155724; border: 2px solid #c3e6cb; }
        .alert-error { background: #f8d7da; color: #721c24; border: 2px solid #f5c6cb; }
        .alert-warning { background: #fff3cd; color: #856404; border: 2px solid #ffeaa7; }
        .alert-info { background: #d1ecf1; color: #0c5460; border: 2px solid #bee5eb; }
        .form-group { margin-bottom: 20px; }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }
        input, select, textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }
        input:focus, select:focus, textarea:focus {
            border-color: #667eea;
            outline: none;
        }
        button {
            padding: 12px 30px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            transition: background 0.3s;
        }
        button:hover { background: #764ba2; }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        .btn-danger {
            background: #dc3545;
        }
        .btn-danger:hover {
            background: #c82333;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        .stat-value { font-size: 36px; font-weight: bold; }
        .stat-label { font-size: 14px; margin-top: 5px; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #667eea;
            color: white;
        }
        tr:hover { background: #f5f5f5; }
        .block {
            background: #f8f9fa;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 10px;
            border-left: 5px solid #667eea;
        }
        .transaction {
            background: white;
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 3px solid #28a745;
        }
        .restricted {
            background: #fff3cd;
            border: 2px solid #ffc107;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🏦 Interbank Settlement Network</h1>
            <div class="subtitle">Permissioned Blockchain with Authentication</div>
        </header>
        
        {% if session.get('username') %}
        <div class="user-info">
            <div>
                <span class="user-badge {{ 'badge-authority' if session.get('role') == 'authority' else 'badge-bank' }}">
                    {{ '🏛️ AUTHORITY' if session.get('role') == 'authority' else '🏦 BANK' }}
                </span>
                <strong>{{ session.get('bank_name') }}</strong> ({{ session.get('username') }})
            </div>
            <div>
                <a href="/logout" style="color: #dc3545; text-decoration: none; font-weight: bold;">Logout →</a>
            </div>
        </div>
        
        <nav>
            <a href="/dashboard">Dashboard</a>
            {% if session.get('role') == 'authority' %}
                <a href="/register_bank">Register Bank</a>
                <a href="/manage_banks">Manage Banks</a>
            {% endif %}
            <a href="/submit_transaction">Submit Transaction</a>
            <a href="/blockchain">View Blockchain</a>
            <a href="/verify">Verify Chain</a>
        </nav>
        {% endif %}
        
        <div class="content">
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">{{ message }}</div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            {% block content %}{% endblock %}
        </div>
    </div>
</body>
</html>
"""

# Landing page for unregistered authority
SETUP_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
<div style="text-align: center; padding: 50px;">
    <h2>🏛️ Initialize Blockchain Network</h2>
    <p style="margin: 20px 0; color: #666;">
        Register the Central Authority to start the permissioned blockchain network
    </p>
    
    <form method="POST" action="/setup_authority" style="max-width: 500px; margin: 30px auto; text-align: left;">
        <div class="form-group">
            <label>Central Bank Name:</label>
            <input type="text" name="bank_name" value="CentralBank" required>
        </div>
        <div class="form-group">
            <label>Admin Username:</label>
            <input type="text" name="username" required placeholder="e.g., central_admin">
        </div>
        <div class="form-group">
            <label>Admin Password:</label>
            <input type="password" name="password" required minlength="6">
        </div>
        <button type="submit" style="width: 100%;">Initialize Network</button>
    </form>
</div>
""")

# Login page
LOGIN_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
<div style="max-width: 500px; margin: 50px auto;">
    <h2 style="text-align: center; margin-bottom: 30px;">🔐 Login</h2>
    
    <form method="POST">
        <div class="form-group">
            <label>Username:</label>
            <input type="text" name="username" required autofocus>
        </div>
        <div class="form-group">
            <label>Password:</label>
            <input type="password" name="password" required>
        </div>
        <button type="submit" style="width: 100%;">Login</button>
    </form>
    
    <div style="text-align: center; margin-top: 20px; color: #666;">
        <small>Contact CentralBank administrator for account credentials</small>
    </div>
</div>
""")

# Dashboard
DASHBOARD_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
<h2>Network Dashboard</h2>

<div class="stats">
    <div class="stat-card">
        <div class="stat-value">{{ stats.blockchain_length }}</div>
        <div class="stat-label">Blocks</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{{ stats.total_banks }}</div>
        <div class="stat-label">Authorized Banks</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{{ stats.pending_transactions }}</div>
        <div class="stat-label">Pending Transactions</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{{ '✓' if stats.chain_valid else '✗' }}</div>
        <div class="stat-label">Chain Status</div>
    </div>
</div>

<h3>Your Permissions</h3>
<table>
    <tr>
        <th>Permission</th>
        <th>Status</th>
    </tr>
    {% if session.get('role') == 'authority' %}
    <tr><td>Register Banks</td><td style="color: green;">✓ Allowed</td></tr>
    <tr><td>Validate Blocks</td><td style="color: green;">✓ Allowed</td></tr>
    <tr><td>Manage Network</td><td style="color: green;">✓ Allowed</td></tr>
    {% else %}
    <tr><td>Register Banks</td><td style="color: red;">✗ Restricted</td></tr>
    <tr><td>Validate Blocks</td><td style="color: red;">✗ Restricted</td></tr>
    <tr><td>Manage Network</td><td style="color: red;">✗ Restricted</td></tr>
    {% endif %}
    <tr><td>Submit Transactions</td><td style="color: green;">✓ Allowed</td></tr>
    <tr><td>View Blockchain</td><td style="color: green;">✓ Allowed</td></tr>
</table>
""")

# Register bank (authority only)
REGISTER_BANK_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
{% if session.get('role') != 'authority' %}
<div class="restricted">
    <h3>🚫 Access Restricted</h3>
    <p>Only CentralBank can register new banks</p>
</div>
{% else %}
<h2>Register New Bank</h2>

<form method="POST">
    <div class="form-group">
        <label>Bank Name:</label>
        <input type="text" name="bank_name" required placeholder="e.g., StateBank">
    </div>
    <div class="form-group">
        <label>Username (for login):</label>
        <input type="text" name="username" required placeholder="e.g., statebank">
    </div>
    <div class="form-group">
        <label>Password (for login):</label>
        <input type="password" name="password" required minlength="6">
    </div>
    <div class="alert alert-info">
        <strong>Note:</strong> Share these credentials securely with the bank administrator
    </div>
    <button type="submit">Register Bank</button>
</form>
{% endif %}
""")

# Manage banks (authority only)
MANAGE_BANKS_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
{% if session.get('role') != 'authority' %}
<div class="restricted">
    <h3>🚫 Access Restricted</h3>
    <p>Only CentralBank can manage banks</p>
</div>
{% else %}
<h2>Manage Banks</h2>

<table>
    <tr>
        <th>Username</th>
        <th>Bank Name</th>
        <th>Role</th>
        <th>Registered</th>
        <th>Status</th>
    </tr>
    {% for bank in banks %}
    <tr>
        <td>{{ bank.username }}</td>
        <td><strong>{{ bank.bank_name }}</strong></td>
        <td>
            {% if bank.role == 'authority' %}
                <span style="color: #f5576c;">🏛️ Authority</span>
            {% else %}
                <span style="color: #00f2fe;">🏦 Bank</span>
            {% endif %}
        </td>
        <td>{{ bank.created_at[:10] }}</td>
        <td>
            {% if bank.is_active %}
                <span style="color: green;">✓ Active</span>
            {% else %}
                <span style="color: red;">✗ Inactive</span>
            {% endif %}
        </td>
    </tr>
    {% endfor %}
</table>
{% endif %}
""")

# Transaction submission
TRANSACTION_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
<h2>Submit Transaction</h2>

<form method="POST">
    <div class="form-group">
        <label>From Bank:</label>
        <input type="text" value="{{ session.get('bank_name') }}" readonly>
    </div>
    <div class="form-group">
        <label>To Bank:</label>
        <select name="to_bank" required>
            <option value="">-- Select Recipient --</option>
            {% for bank in banks %}
                {% if bank != session.get('bank_name') %}
                <option value="{{ bank }}">{{ bank }}</option>
                {% endif %}
            {% endfor %}
        </select>
    </div>
    <div class="form-group">
        <label>Amount (PKR):</label>
        <input type="number" name="amount" required min="1" step="0.01">
    </div>
    <div class="form-group">
        <label>Details (Optional):</label>
        <textarea name="details" rows="3" placeholder="Transaction description"></textarea>
    </div>
    <button type="submit">Submit Transaction</button>
</form>

<h3 style="margin-top: 40px;">Pending Transactions ({{ pending_count }})</h3>
{% if session.get('role') == 'authority' %}
<div style="margin: 15px 0;">
    <form method="POST" action="/propose_and_validate" style="display: inline;">
        <button type="submit">Propose & Validate Block (Authority Only)</button>
    </form>
</div>
{% else %}
<div class="alert alert-warning">
    Only CentralBank can validate blocks. Transactions will wait for authority approval.
</div>
{% endif %}
""")

# Blockchain view
BLOCKCHAIN_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
<h2>Blockchain Explorer</h2>
{% for block in blocks %}
    <div class="block">
        <div style="display: flex; justify-content: space-between; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 2px solid #ddd;">
            <div>
                <h3>Block #{{ block.index }}</h3>
                <div style="font-family: monospace; font-size: 12px; color: #666;">
                    Hash: {{ block.hash[:32] }}...
                </div>
            </div>
            <div style="text-align: right;">
                <div><strong>Timestamp:</strong> {{ block.timestamp[:19] }}</div>
                <div><strong>Transactions:</strong> {{ block.transaction_count }}</div>
            </div>
        </div>
        <div><strong>Previous Hash:</strong> <span style="font-family: monospace; font-size: 12px; color: #666;">{{ block.previous_hash[:32] }}...</span></div>
        <div style="margin-top: 10px;">
            <strong>Authority:</strong> 
            {% if block.authority_signature %}
                <span style="color: green; font-weight: bold;">✓ Validated by CentralBank</span>
            {% else %}
                <span style="color: red;">✗ Unsigned</span>
            {% endif %}
        </div>
        
        {% if block.transactions %}
            <h4 style="margin-top: 15px;">Transactions:</h4>
            {% for tx in block.transactions %}
                <div class="transaction">
                    <strong>{{ tx.from_bank }}</strong> → <strong>{{ tx.to_bank }}</strong>: 
                    {{ "{:,.0f}".format(tx.amount) }} PKR
                    <div style="font-size: 12px; color: #666; margin-top: 5px;">
                        ID: {{ tx.transaction_id }}
                    </div>
                </div>
            {% endfor %}
        {% endif %}
    </div>
{% endfor %}
""")

# Verify chain
VERIFY_TEMPLATE = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", """
<h2>Chain Integrity Verification</h2>
<form method="POST">
    <button type="submit">Verify Chain Now</button>
</form>

{% if report %}
    <div class="alert {{ 'alert-success' if report.chain_valid else 'alert-error' }}" style="margin-top: 20px;">
        <h3>{{ '✓ Chain is Valid' if report.chain_valid else '✗ Chain is Invalid' }}</h3>
        <p><strong>Total Blocks:</strong> {{ report.total_blocks }}</p>
        <p><strong>Verified At:</strong> {{ report.timestamp }}</p>
        
        {% if report.issues %}
            <h4 style="margin-top: 15px;">Issues Found:</h4>
            <ul>
                {% for issue in report.issues %}
                    <li>{{ issue }}</li>
                {% endfor %}
            </ul>
        {% else %}
            <p style="margin-top: 10px;">✓ No integrity issues detected.</p>
        {% endif %}
    </div>
{% endif %}
""")


# ========== ROUTES ==========

@app.route('/')
def index():
    """Landing page - setup or login"""
    if not authority_exists:
        return render_template_string(SETUP_TEMPLATE)
    
    if 'username' in session:
        return redirect(url_for('dashboard'))
    
    return redirect(url_for('login'))

@app.route('/setup_authority', methods=['POST'])
def setup_authority():
    """Setup central authority (first time only)"""
    global authority_exists
    
    bank_name = request.form.get('bank_name')
    username = request.form.get('username')
    password = request.form.get('password')
    
    success, msg = network.register_authority(bank_name, username, password)
    
    if success:
        authority_exists = True
        flash(msg, 'success')
        return redirect(url_for('login'))
    else:
        flash(msg, 'error')
        return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if 'username' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        success, result = network.authenticate(username, password)
        
        if success:
            session['username'] = result['username']
            session['bank_name'] = result['bank_name']
            session['role'] = result['role']
            flash(f"Welcome, {result['bank_name']}!", 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(result, 'error')
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    flash("Logged out successfully", 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Dashboard"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    stats = network.get_network_status()
    return render_template_string(DASHBOARD_TEMPLATE, stats=stats)

@app.route('/register_bank', methods=['GET', 'POST'])
def register_bank():
    """Register new bank (authority only)"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        bank_name = request.form.get('bank_name')
        username = request.form.get('username')
        password = request.form.get('password')
        
        success, msg = network.register_bank(
            bank_name, username, password, 
            session['username']
        )
        
        if success:
            flash(msg, 'success')
        else:
            flash(msg, 'error')
    
    return render_template_string(REGISTER_BANK_TEMPLATE)

@app.route('/manage_banks')
def manage_banks():
    """Manage all banks (authority only)"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    banks = network.get_all_banks()
    return render_template_string(MANAGE_BANKS_TEMPLATE, banks=banks)

@app.route('/submit_transaction', methods=['GET', 'POST'])
def submit_transaction():
    """Submit transaction"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    banks = list(network.authorized_nodes.keys())
    pending_count = network.transaction_pool.size()
    
    if request.method == 'POST':
        to_bank = request.form.get('to_bank')
        amount = float(request.form.get('amount'))
        details = request.form.get('details', '')
        
        tx = network.submit_transaction(
            session['bank_name'],
            to_bank,
            amount,
            details
        )
        
        if tx:
            flash(f"Transaction {tx.transaction_id} submitted successfully!", 'success')
            pending_count = network.transaction_pool.size()
        else:
            flash("Transaction failed", 'error')
    
    return render_template_string(TRANSACTION_TEMPLATE, banks=banks, pending_count=pending_count)

@app.route('/propose_and_validate', methods=['POST'])
def propose_and_validate():
    """Propose and validate block (authority only)"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if session['role'] != 'authority':
        flash("Only CentralBank can validate blocks!", 'error')
        return redirect(url_for('submit_transaction'))
    
    # Propose
    proposal = network.propose_block(session['username'])
    
    if not proposal:
        flash("No transactions to create block", 'warning')
        return redirect(url_for('submit_transaction'))
    
    # Validate
    block = network.validate_block(proposal, session['username'])
    
    if block:
        flash(f"Block #{block.index} validated and added successfully!", 'success')
    else:
        flash("Block validation failed", 'error')
    
    return redirect(url_for('blockchain_view'))

@app.route('/blockchain')
def blockchain_view():
    """View blockchain"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    blocks = [b.to_dict() for b in network.blockchain.get_all_blocks()]
    return render_template_string(BLOCKCHAIN_TEMPLATE, blocks=blocks)

@app.route('/verify', methods=['GET', 'POST'])
def verify():
    """Verify chain"""
    if 'username' not in session:
        return redirect(url_for('login'))
    
    report = None
    if request.method == 'POST':
        report = network.blockchain.detect_tampering()
    
    return render_template_string(VERIFY_TEMPLATE, report=report)


if __name__ == '__main__':
    print("\n" + "="*70)
    print("  PERMISSIONED BLOCKCHAIN - AUTHENTICATED WEB INTERFACE")
    print("="*70)
    print("\n✓ Starting Flask server...")
    print("✓ Open your browser and go to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
