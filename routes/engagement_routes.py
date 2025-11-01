from flask import Blueprint, request, jsonify, redirect, url_for, flash, render_template
from flask_login import login_required, current_user
from extensions import db
from models.engagement import Comment, Like, Bookmark
from models.post import Post


engagement_bp = Blueprint('engagement', __name__, url_prefix='/engagement')


@engagement_bp.route('/comment', methods=['POST'])
@login_required
def add_comment():
    post_id = request.form.get('post_id')
    content = request.form.get('content', '').strip()
    parent_id = request.form.get('parent_id')
    if not content:
        flash('Comment cannot be empty', 'danger')
        return redirect(request.referrer or url_for('index'))
    comment = Comment(post_id=post_id, author_id=current_user.id, content=content, parent_id=parent_id)
    db.session.add(comment)
    db.session.commit()
    flash('Comment added', 'success')
    return redirect(request.referrer or url_for('posts.view_post', post_id=post_id))


@engagement_bp.route('/like/post/<int:post_id>', methods=['POST'])
@login_required
def like_post(post_id):
    post = Post.query.get_or_404(post_id)
    existing = Like.query.filter_by(user_id=current_user.id, post_id=post.id).first()
    if existing:
        db.session.delete(existing)
        action = 'removed'
    else:
        db.session.add(Like(user_id=current_user.id, post_id=post.id))
        action = 'added'
    db.session.commit()
    if request.is_json:
        return jsonify({'status': 'ok', 'action': action})
    return redirect(request.referrer or url_for('posts.view_post', post_id=post_id))


@engagement_bp.route('/like/comment/<int:comment_id>', methods=['POST'])
@login_required
def like_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    existing = Like.query.filter_by(user_id=current_user.id, comment_id=comment.id).first()
    if existing:
        db.session.delete(existing)
    else:
        db.session.add(Like(user_id=current_user.id, comment_id=comment.id))
    db.session.commit()
    return redirect(request.referrer or url_for('posts.view_post', post_id=comment.post_id))


@engagement_bp.route('/bookmark/<int:post_id>', methods=['POST'])
@login_required
def toggle_bookmark(post_id):
    post = Post.query.get_or_404(post_id)
    existing = Bookmark.query.filter_by(user_id=current_user.id, post_id=post.id).first()
    if existing:
        db.session.delete(existing)
        action = 'removed'
    else:
        db.session.add(Bookmark(user_id=current_user.id, post_id=post.id))
        action = 'added'
    db.session.commit()
    if request.is_json:
        return jsonify({'status': 'ok', 'action': action})
    return redirect(request.referrer or url_for('posts.view_post', post_id=post_id))


@engagement_bp.route('/bookmarks')
@login_required
def list_bookmarks():
    bookmarks = Bookmark.query.filter_by(user_id=current_user.id).all()
    post_ids = [b.post_id for b in bookmarks]
    posts = Post.query.filter(Post.id.in_(post_ids)).order_by(Post.created_at.desc()).all() if post_ids else []
    return render_template('bookmarks.html', posts=posts)


