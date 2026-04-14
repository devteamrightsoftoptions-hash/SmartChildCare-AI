content = """{% extends 'base.html' %}

{% block title %}Dashboard | Smart Child Care{% endblock %}

{% block extra_css %}
<style>
    /* Essential navbar fixes - ensure buttons are clickable */
    .navbar {
        position: relative !important;
        z-index: 1000 !important;
    }

    .nav-links a {
        position: relative !important;
        z-index: 1001 !important;
        pointer-events: auto !important;
    }

    .floating-shapes {
        pointer-events: none !important;
    }

    .shape {
        pointer-events: none !important;
    }

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    body {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
        position: relative;
        overflow-x: hidden;
    }

    body::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background:
            radial-gradient(circle at 20% 80%, rgba(102, 126, 234, 0.1) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(118, 75, 162, 0.1) 0%, transparent 50%);
        pointer-events: none;
        z-index: 1;
    }

    .main-content {
        max-width: 1400px;
        margin: 0 auto;
        padding: 20px;
        position: relative;
        z-index: 2;
    }

    /* Animated Background Elements */
    .floating-shapes {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        overflow: hidden;
        z-index: 0;
    }

    .shape {
        position: absolute;
        opacity: 0.1;
        animation: float 20s infinite ease-in-out;
    }

    .shape:nth-child(1) {
        width: 80px;
        height: 80px;
        background: linear-gradient(45deg, #667eea, #764ba2);
        border-radius: 50%;
        top: 20%;
        left: 10%;
        animation-delay: 0s;
    }

    .shape:nth-child(2) {
        width: 120px;
        height: 120px;
        background: linear-gradient(45deg, #764ba2, #667eea);
        border-radius: 30% 70% 70% 30% / 30% 30% 70% 70%;
        top: 60%;
        right: 10%;
        animation-delay: 5s;
    }

    .shape:nth-child(3) {
        width: 60px;
        height: 60px;
        background: linear-gradient(45deg, #667eea, #764ba2);
        border-radius: 50%;
        bottom: 20%;
        left: 30%;
        animation-delay: 10s;
    }

    @keyframes float {

        0%,
        100% {
            transform: translateY(0px) rotate(0deg);
        }

        33% {
            transform: translateY(-20px) rotate(120deg);
        }

        66% {
            transform: translateY(20px) rotate(240deg);
        }
    }

    /* Enhanced Dashboard Header */
    .dashboard-header {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 2.5rem;
        border-radius: 24px;
        box-shadow:
            0 20px 40px rgba(0, 0, 0, 0.1),
            0 0 0 1px rgba(255, 255, 255, 0.05);
        margin-bottom: 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        position: relative;
        overflow: hidden;
    }

    .dashboard-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2, #667eea);
        background-size: 200% 100%;
        animation: shimmer 3s ease-in-out infinite;
    }

    @keyframes shimmer {
        0% {
            background-position: -200% 0;
        }

        100% {
            background-position: 200% 0;
        }
    }

    .welcome-section h1 {
        color: #1a202c;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .welcome-section p {
        color: #64748b;
        font-size: 1.1rem;
        margin: 0;
    }

    .add-child-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 14px 28px;
        border: none;
        border-radius: 50px;
        text-decoration: none;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        position: relative;
        overflow: hidden;
    }

    .admin-panel-btn {
        background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);
        color: white;
        padding: 14px 28px;
        border: none;
        border-radius: 50px;
        text-decoration: none;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(220, 53, 69, 0.3);
        position: relative;
        overflow: hidden;
        margin-right: 1rem;
    }

    .admin-panel-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(220, 53, 69, 0.4);
    }

    .header-actions {
        display: flex;
        align-items: center;
        gap: 1rem;
    }

    .add-child-btn::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: left 0.5s;
    }

    .add-child-btn:hover::before {
        left: 100%;
    }

    .add-child-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }

    /* Stats Overview Section */
    .stats-overview {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1.5rem;
        margin-bottom: 2rem;
    }

    .stat-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 1.5rem;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
    }

    .stat-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #667eea, #764ba2);
    }

    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
    }

    .stat-icon {
        width: 60px;
        height: 60px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        margin-bottom: 1rem;
        position: relative;
    }

    .stat-icon::after {
        content: '';
        position: absolute;
        inset: -2px;
        border-radius: 16px;
        padding: 2px;
        background: linear-gradient(45deg, #667eea, #764ba2);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        opacity: 0.3;
    }

    .stat-icon.blue {
        background: linear-gradient(135deg, #3b82f6, #1d4ed8);
        color: white;
    }

    .stat-icon.green {
        background: linear-gradient(135deg, #10b981, #059669);
        color: white;
    }

    .stat-icon.purple {
        background: linear-gradient(135deg, #8b5cf6, #7c3aed);
        color: white;
    }

    .stat-icon.orange {
        background: linear-gradient(135deg, #f59e0b, #d97706);
        color: white;
    }

    .stat-value {
        font-size: 2rem;
        font-weight: 800;
        color: #1a202c;
        margin-bottom: 0.25rem;
    }

    .stat-label {
        color: #64748b;
        font-size: 0.9rem;
        font-weight: 500;
    }

    /* Enhanced Children Grid */
    .children-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
        gap: 2rem;
        margin-bottom: 2rem;
    }

    .child-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 24px;
        padding: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }

    .child-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2);
        background-size: 200% 100%;
        animation: shimmer 3s ease-in-out infinite;
    }

    .child-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
    }

    .child-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .child-avatar {
        width: 70px;
        height: 70px;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2rem;
        position: relative;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
    }

    .child-avatar::after {
        content: '';
        position: absolute;
        inset: -3px;
        border-radius: 20px;
        padding: 3px;
        background: linear-gradient(45deg, #667eea, #764ba2);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        opacity: 0.2;
    }

    .child-info h3 {
        color: #1a202c;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }

    .gender-age {
        color: #64748b;
        font-size: 0.9rem;
        font-weight: 500;
    }

    .child-stats {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .stat-item {
        background: linear-gradient(135deg, #f8fafc, #f1f5f9);
        padding: 1rem;
        border-radius: 16px;
        border: 1px solid rgba(148, 163, 184, 0.1);
    }

    .stat-item .label {
        color: #64748b;
        font-size: 0.8rem;
        font-weight: 500;
        display: block;
        margin-bottom: 0.25rem;
    }

    .stat-item .value {
        color: #1a202c;
        font-size: 1.2rem;
        font-weight: 700;
    }

    .updated-section {
        background: linear-gradient(135deg, #10b981, #059669);
        color: white;
        padding: 0.75rem 1rem;
        border-radius: 12px;
        font-size: 0.8rem;
        margin: 0.75rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        animation: slideIn 0.5s ease-out;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
    }

    .updated-section i {
        font-size: 0.7rem;
    }

    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(-5px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .child-actions {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 0.75rem;
        margin-top: 1.5rem;
    }

    .action-btn {
        padding: 12px 8px;
        border: none;
        border-radius: 12px;
        text-decoration: none;
        text-align: center;
        font-size: 0.75rem;
        font-weight: 600;
        transition: all 0.3s ease;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
        position: relative;
        overflow: hidden;
    }

    .action-btn::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: left 0.5s;
    }

    .action-btn:hover::before {
        left: 100%;
    }

    .action-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
    }

    .action-btn i {
        display: block;
        font-size: 1rem;
        margin-bottom: 0.25rem;
    }

    .edit-btn {
        background: linear-gradient(135deg, #f59e0b, #d97706);
        box-shadow: 0 4px 12px rgba(245, 158, 11, 0.2);
    }

    .edit-btn:hover {
        box-shadow: 0 8px 20px rgba(245, 158, 11, 0.3);
    }

    .delete-btn {
        background: linear-gradient(135deg, #ef4444, #dc2626);
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2);
    }

    .delete-btn:hover {
        box-shadow: 0 8px 20px rgba(239, 68, 68, 0.3);
    }

    /* Quick Actions Section */
    .quick-actions {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 2rem;
        border-radius: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        margin-bottom: 2rem;
    }

    .quick-actions h2 {
        color: #1a202c;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .quick-actions-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
    }

    .quick-action-btn {
        background: linear-gradient(135deg, #f8fafc, #f1f5f9);
        border: 1px solid rgba(148, 163, 184, 0.1);
        padding: 1.5rem;
        border-radius: 16px;
        text-decoration: none;
        color: #1a202c;
        transition: all 0.3s ease;
        text-align: center;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 0.75rem;
    }

    .quick-action-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
    }

    .quick-action-btn i {
        font-size: 2rem;
        color: #667eea;
        transition: all 0.3s ease;
    }

    .quick-action-btn:hover i {
        color: white;
    }

    /* No Children State */
    .no-children {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 4rem 2rem;
        border-radius: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        text-align: center;
        color: #1a202c;
    }

    .no-children i {
        font-size: 4rem;
        color: #667eea;
        margin-bottom: 1rem;
        opacity: 0.7;
    }

    .no-children h3 {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 1rem;
    }

    .no-children p {
        color: #64748b;
        margin-bottom: 2rem;
        font-size: 1.1rem;
    }

    /* Responsive Design */
    @media (max-width: 768px) {
        .main-content {
            padding: 15px;
        }

        .dashboard-header {
            flex-direction: column;
            text-align: center;
            gap: 1.5rem;
            padding: 2rem;
        }

        .welcome-section h1 {
            font-size: 2rem;
        }

        .stats-overview {
            grid-template-columns: 1fr 1fr;
        }

        .children-grid {
            grid-template-columns: 1fr;
        }

        .child-actions {
            grid-template-columns: 1fr 1fr;
            gap: 0.5rem;
        }

        .action-btn {
            font-size: 0.7rem;
            padding: 10px 6px;
        }

        .quick-actions-grid {
            grid-template-columns: 1fr;
        }
    }

    @media (max-width: 480px) {
        .stats-overview {
            grid-template-columns: 1fr;
        }

        .child-actions {
            grid-template-columns: 1fr;
        }
    }
</style>
{% endblock %}

{% block content %}
<!-- Animated Background -->
<div class="floating-shapes">
    <div class="shape"></div>
    <div class="shape"></div>
    <div class="shape"></div>
</div>

<div class="main-content">
    <!-- Enhanced Dashboard Header -->
    <div class="dashboard-header">
        <div class="welcome-section">
            <h1>Welcome, {{ name }}! 👋</h1>
            <p>Manage your children's growth and development journey</p>
        </div>
        <div class="header-actions">
            {% if is_superuser %}
            <a href="/admin/" class="admin-panel-btn" title="Go to Django Admin Panel">
                <i class="fas fa-cog"></i> Admin Panel
            </a>
            {% endif %}
            <a href="{% url 'child_add' %}" class="add-child-btn">
                <i class="fas fa-plus"></i> Add Child
            </a>
        </div>
    </div>

    <!-- Stats Overview -->
    <div class="stats-overview">
        <div class="stat-card">
            <div class="stat-icon blue">
                <i class="fas fa-child"></i>
            </div>
            <div class="stat-value">{{ children.count }}</div>
            <div class="stat-label">Total Children</div>
        </div>
    </div>

    <!-- Quick Actions -->
    <div class="quick-actions">
        <h2><i class="fas fa-bolt"></i> Quick Actions</h2>
        <div class="quick-actions-grid">
            <a href="{% url 'education_resources' %}" class="quick-action-btn">
                <i class="fas fa-book"></i>
                <span>Education Resources</span>
            </a>
            <a href="{% url 'health_analysis_page' %}" class="quick-action-btn">
                <i class="fas fa-file-medical-alt"></i>
                <span>Health Analysis Tool</span>
            </a>
            {% if children %}
            <a href="{% url 'growth_add' children.first.id %}" class="quick-action-btn">
                <i class="fas fa-ruler"></i>
                <span>Add Growth Record</span>
            </a>
            <a href="{% url 'vaccination_schedule' children.first.id %}" class="quick-action-btn">
                <i class="fas fa-syringe"></i>
                <span>Vaccination Schedule</span>
            </a>
            <a href="{% url 'milestones_overview' children.first.id %}" class="quick-action-btn">
                <i class="fas fa-star"></i>
                <span>Development Milestones</span>
            </a>
            {% else %}
            <a href="#" class="quick-action-btn" style="pointer-events: none; opacity: 0.5;" title="Add a child first">
                <i class="fas fa-ruler"></i>
                <span>Add Growth Record</span>
            </a>
            <a href="#" class="quick-action-btn" style="pointer-events: none; opacity: 0.5;" title="Add a child first">
                <i class="fas fa-syringe"></i>
                <span>Age-Based Vaccines</span>
            </a>
            <a href="#" class="quick-action-btn" style="pointer-events: none; opacity: 0.5;" title="Add a child first">
                <i class="fas fa-star"></i>
                <span>Development Milestones</span>
            </a>
            {% endif %}
        </div>
    </div>

    {% if children %}
    <!-- Enhanced Children Grid -->
    <div class="children-grid">
        {% for child in children %}
        <div class="child-card">
            <div class="child-header">
                <div class="child-avatar">
                    {% if child.gender == 'male' %}
                    <i class="fas fa-boy"></i>
                    {% else %}
                    <i class="fas fa-girl"></i>
                    {% endif %}
                </div>
                <div class="child-info">
                    <h3>{{ child.child_name }}</h3>
                    <p class="gender-age">
                        {% if child.gender == 'male' %}👦 Male{% else %}👧 Female{% endif %} •
                        {% with age=child.get_age_years_months %}{{ age.0 }}y {{ age.1 }}m{% endwith %}
                    </p>
                </div>
            </div>

            <div class="child-stats">
                <div class="stat-item">
                    <span class="label">📏 Height</span>
                    <span class="value">{% if child.current_height %}{{ child.current_height }} cm{% else %}--{% endif %}</span>
                </div>
                <div class="stat-item">
                    <span class="label">⚖️ Weight</span>
                    <span class="value">{% if child.current_weight %}{{ child.current_weight }} kg{% else %}--{% endif %}</span>
                </div>
                <div class="stat-item">
                    <span class="label">🧬 BMI</span>
                    <span class="value">{{ child.get_bmi }}</span>
                </div>
            </div>

            {% if child.last_updated %}
            <div class="updated-section">
                <i class="fas fa-clock"></i>
                <span>Updated: {{ child.last_updated|date:"M d, Y" }}</span>
            </div>
            {% endif %}

            <div class="child-actions">
                <a href="{% url 'growth_list' child.id %}" class="action-btn">
                    <i class="fas fa-chart-line"></i>
                    <span>Growth</span>
                </a>
                <a href="{% url 'milestones_overview' child.id %}" class="action-btn">
                    <i class="fas fa-trophy"></i>
                    <span>Milestones</span>
                </a>
                <a href="{% url 'vaccination_schedule' child.id %}" class="action-btn">
                    <i class="fas fa-syringe"></i>
                    <span>Vaccination Schedule</span>
                </a>
                <a href="{% url 'smart_reminders' child.id %}" class="action-btn">
                    <i class="fas fa-bell"></i>
                    <span>Reminders</span>
                </a>
                <a href="{% url 'child_edit' child.id %}" class="action-btn edit-btn">
                    <i class="fas fa-edit"></i>
                    <span>Edit</span>
                </a>
                {% if user.is_superuser %}
                <a href="{% url 'child_delete' child.id %}" class="action-btn delete-btn"
                    onclick="return confirm('Are you sure you want to delete this child record?')">
                    <i class="fas fa-trash"></i>
                    <span>Delete</span>
                </a>
                {% endif %}
            </div>
        </div>
        {% endfor %}
    </div>
    {% else %}
    <!-- Enhanced No Children State -->
    <div class="no-children">
        <i class="fas fa-child"></i>
        <h3>No Children Added Yet</h3>
        <p>Start tracking your child's growth and development by adding your first child profile</p>
        <a href="{% url 'child_add' %}" class="add-child-btn">
            <i class="fas fa-plus"></i> Add Your First Child
        </a>
    </div>
    {% endif %}
</div>
{% endblock %}

{% block footer %}
<!-- Footer removed for dashboard page -->
{% endblock %}
"""

with open(r"e:\project\Smart child care\smart child care\django_cgp\templates\dashboard.html", "w", encoding="utf-8") as f:
    f.write(content)
print("Done")
