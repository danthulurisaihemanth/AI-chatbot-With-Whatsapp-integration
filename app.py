from flask import Flask, render_template, redirect, url_for
from flask_login import login_required, current_user
from flask_jwt_extended import jwt_required, get_jwt_identity

from config import Config
from extensions import init_extensions, db, login_manager, jwt
from error_handlers import register_error_handlers
from routes.auth_routes import auth_bp
from routes.post_routes import posts_bp
from routes.taxonomy_routes import taxonomy_bp
from routes.author_routes import author_bp
from routes.engagement_routes import engagement_bp
from routes.site_routes import site_bp
from resources.post_resource import register_api
from models import User, Post, Category
from utils import admin_required
from sqlalchemy import func

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    init_extensions(app)

    # Register error handlers
    register_error_handlers(app)

    # JWT user identity mapping
    @jwt.user_identity_loader
    def user_identity_lookup(user_id):
        return user_id

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        identity = jwt_data["sub"]
        return User.query.filter_by(id=identity).one_or_none()

    # Flask-Login user loader
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(taxonomy_bp)
    app.register_blueprint(author_bp)
    app.register_blueprint(engagement_bp)
    app.register_blueprint(site_bp)

    # Register API resources
    register_api(app)

    # Main routes
    @app.route('/')
    def index():
        latest_posts = Post.query.filter_by(status='published').order_by(Post.created_at.desc()).limit(6).all()
        featured_posts = Post.query.filter_by(status='published', featured=True).order_by(Post.created_at.desc()).limit(4).all()
        trending_posts = Post.query.filter_by(status='published').order_by(Post.views.desc()).limit(4).all()
        categories = Category.query.order_by(Category.name.asc()).limit(10).all()
        return render_template('index.html', latest_posts=latest_posts, featured_posts=featured_posts, trending_posts=trending_posts, categories=categories)

    @app.route('/dashboard')
    @login_required
    def dashboard():
        user_posts = current_user.posts.order_by(Post.created_at.desc()).all()
        return render_template('dashboard.html', posts=user_posts)

    @app.route('/admin')
    @login_required
    @admin_required
    def admin_dashboard():
        users = User.query.all()
        posts = Post.query.all()

        # Posts by day (last 14 days)
        days = 14
        posts_by_day = (
            db.session.query(func.date(Post.created_at).label('d'), func.count(Post.id))
            .filter(Post.created_at >= func.date(func.now() - func.interval(f'{days} day')))
            .group_by('d')
            .order_by('d')
            .all()
        )
        posts_by_day_labels = [str(r[0]) for r in posts_by_day]
        posts_by_day_counts = [int(r[1]) for r in posts_by_day]

        # Top authors by views (sum of post views)
        top_authors_rows = (
            db.session.query(User.username, func.sum(Post.views).label('views_sum'))
            .join(Post, Post.author_id == User.id)
            .group_by(User.id)
            .order_by(func.sum(Post.views).desc())
            .limit(5)
            .all()
        )
        top_authors = [{'username': r[0], 'views': int(r[1] or 0)} for r in top_authors_rows]

        return render_template(
            'admin_dashboard.html',
            users=users,
            posts=posts,
            posts_by_day_labels=posts_by_day_labels,
            posts_by_day_counts=posts_by_day_counts,
            top_authors=top_authors,
        )

    # Create tables and default admin
    with app.app_context():
        db.create_all()

        # Create admin user if not exists
        if not User.query.filter_by(email='admin@blog.com').first():
            admin = User(
                username='admin',
                email='admin@blog.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()

    # Add this to app.py for testing
    @app.route('/whoami')
    @login_required
    def whoami():
        return f'Logged in as: {current_user.username}, role: {current_user.role}'
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)