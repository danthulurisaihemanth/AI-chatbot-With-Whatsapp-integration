from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.post import Post
from models.user import User
from models.engagement import Comment, Like, Bookmark
from models.taxonomies import Category
from forms.auth_forms import PostForm
from extensions import db, csrf
from utils import send_new_post_notifications

posts_bp = Blueprint('posts', __name__, url_prefix='/posts')


def _populate_form_choices(form):
    """Populate category choices from DB."""
    categories = Category.query.order_by(Category.name).all()
    form.category_id.choices = [(0, '— No Category —')] + [(c.id, c.name) for c in categories]

# ------------------------
# WEB ROUTES
# ------------------------

@posts_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_post():
    form = PostForm()
    _populate_form_choices(form)
    if form.validate_on_submit():
        cat_id = form.category_id.data if form.category_id.data else None
        post = Post(
            title=form.title.data,
            content=form.content.data,
            summary=form.summary.data,
            tags=form.tags.data,
            status=form.status.data,
            cover_image=form.cover_image.data or None,
            category_id=cat_id if cat_id != 0 else None,
            author_id=current_user.id
        )
        # Auto-calculate reading time
        words = len(post.content.split())
        post.reading_time_minutes = max(1, words // 200)
        db.session.add(post)
        db.session.commit()
        if post.status == 'published':
            send_new_post_notifications(post)
        flash('Post created successfully!', 'success')
        return redirect(url_for('posts.view_post', post_id=post.id))
    return render_template('create_post.html', form=form)


@posts_bp.route('/<int:post_id>')
def view_post(post_id):
    post = Post.query.get_or_404(post_id)

    # Compute reading time if missing (approx 200 wpm)
    if not post.reading_time_minutes and post.content:
        words = len(post.content.split())
        post.reading_time_minutes = max(1, words // 200)

    # Increment views
    post.views += 1
    db.session.commit()

    # Engagement data
    likes_count = Like.query.filter_by(post_id=post.id).count()
    user_liked = False
    user_bookmarked = False
    if current_user.is_authenticated:
        user_liked = Like.query.filter_by(user_id=current_user.id, post_id=post.id).first() is not None
        user_bookmarked = Bookmark.query.filter_by(user_id=current_user.id, post_id=post.id).first() is not None

    # Comments (top-level)
    comments = Comment.query.filter_by(post_id=post.id, parent_id=None).order_by(Comment.created_at.asc()).all()

    # Related posts: same category, latest
    related_posts = []
    if post.category_id:
        related_posts = (
            Post.query.filter(Post.id != post.id, Post.status == 'published', Post.category_id == post.category_id)
            .order_by(Post.created_at.desc())
            .limit(3)
            .all()
        )

    return render_template(
        'post_detail.html',
        post=post,
        comments=comments,
        likes_count=likes_count,
        user_liked=user_liked,
        user_bookmarked=user_bookmarked,
        related_posts=related_posts,
    )


@posts_bp.route('/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id and current_user.role != 'admin':
        abort(403)
    form = PostForm(obj=post)
    _populate_form_choices(form)
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.summary = form.summary.data
        post.tags = form.tags.data
        post.status = form.status.data
        post.cover_image = form.cover_image.data or None
        post.category_id = form.category_id.data if form.category_id.data != 0 else None
        words = len(post.content.split())
        post.reading_time_minutes = max(1, words // 200)
        db.session.commit()
        if post.status == 'published':
            send_new_post_notifications(post)
        flash('Post updated successfully!', 'success')
        return redirect(url_for('posts.view_post', post_id=post.id))
    return render_template('edit_post.html', form=form, post=post)


@posts_bp.route('/<int:post_id>/delete', methods=['POST'])
@csrf.exempt
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('dashboard'))


@posts_bp.route('/all', methods=['GET'])
def all_posts():
    q = request.args.get('q', '').strip()
    tag = request.args.get('tag', '').strip()
    sort = request.args.get('sort', 'latest')  # latest, popular
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 9, type=int)

    query = Post.query.filter_by(status='published')

    if q:
        query = query.filter(
            Post.title.ilike(f"%{q}%") | Post.content.ilike(f"%{q}%")
        )

    if tag:
        query = query.filter(Post.tags.ilike(f"%{tag}%"))

    if sort == 'popular':
        query = query.order_by(Post.views.desc())
    else:
        query = query.order_by(Post.created_at.desc())

    pagination = db.paginate(query, page=page, per_page=per_page, error_out=False)
    posts = pagination.items

    # Get distinct tags (or categories) for dropdown
    tag_data = db.session.query(Post.tags).distinct().all()
    tags = [t[0] for t in tag_data if t[0]]

    return render_template('posts/all_posts.html', posts=posts, tags=tags, pagination=pagination, sort=sort)

# ------------------------
# API ROUTES
# ------------------------

@posts_bp.route('/api', methods=['POST'])
@jwt_required()
def create_post_api():
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if 'publisher' not in claims.get('roles', []) and 'admin' not in claims.get('roles', []):
        abort(403, 'Insufficient permissions')
    data = request.get_json()
    post = Post(
        title=data.get('title'),
        content=data.get('content'),
        summary=data.get('summary'),
        tags=data.get('tags'),
        status=data.get('status', 'draft'),
        author_id=current_user_id
    )
    db.session.add(post)
    db.session.commit()
    return jsonify(post.to_dict()), 201


@posts_bp.route('/api', methods=['GET'])
@jwt_required(optional=True)
def get_posts_api():
    posts = Post.query.filter_by(status='published').all()
    return jsonify([post.to_dict() for post in posts]), 200


@posts_bp.route('/api/<int:post_id>', methods=['PUT'])
@jwt_required()
def update_post_api(post_id):
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user_id and 'admin' not in claims.get('roles', []):
        abort(403, 'Insufficient permissions')
    data = request.get_json()
    post.title = data.get('title', post.title)
    post.content = data.get('content', post.content)
    post.summary = data.get('summary', post.summary)
    post.tags = data.get('tags', post.tags)
    post.status = data.get('status', post.status)
    db.session.commit()
    return jsonify(post.to_dict()), 200


@posts_bp.route('/api/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_post_api(post_id):
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user_id and 'admin' not in claims.get('roles', []):
        abort(403, 'Insufficient permissions')
    db.session.delete(post)
    db.session.commit()
    return jsonify({'message': 'Post deleted successfully'}), 200
