from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import User
from models.post import Post
from extensions import db


author_bp = Blueprint('author', __name__, url_prefix='/author')


@author_bp.route('/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    posts = Post.query.filter_by(author_id=user.id, status='published').order_by(Post.created_at.desc()).all()
    return render_template('author/profile.html', author=user, posts=posts)


@author_bp.route('/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.bio = request.form.get('bio')
        current_user.avatar_url = request.form.get('avatar_url')
        current_user.website_url = request.form.get('website_url')
        current_user.twitter_url = request.form.get('twitter_url')
        current_user.linkedin_url = request.form.get('linkedin_url')
        current_user.github_url = request.form.get('github_url')
        db.session.commit()
        flash('Profile updated', 'success')
        return redirect(url_for('author.profile', username=current_user.username))
    return render_template('author/edit_profile.html', author=current_user)


