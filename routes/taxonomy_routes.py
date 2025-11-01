from flask import Blueprint, render_template, abort
from models.taxonomies import Category, Tag
from models.post import Post


taxonomy_bp = Blueprint('taxonomy', __name__, url_prefix='')


@taxonomy_bp.route('/categories')
def list_categories():
    categories = Category.query.order_by(Category.name.asc()).all()
    return render_template('categories.html', categories=categories)


@taxonomy_bp.route('/tags')
def list_tags():
    tags = Tag.query.order_by(Tag.name.asc()).all()
    return render_template('tags.html', tags=tags)


@taxonomy_bp.route('/category/<slug>')
def category_page(slug):
    category = Category.query.filter_by(slug=slug).first()
    if not category:
        abort(404)
    posts = Post.query.filter_by(status='published', category_id=category.id).order_by(Post.created_at.desc()).all()
    return render_template('category.html', category=category, posts=posts)


@taxonomy_bp.route('/tag/<slug>')
def tag_page(slug):
    tag = Tag.query.filter_by(slug=slug).first()
    if not tag:
        abort(404)
    # Join via PostTag
    posts = (
        Post.query.join('post_tags')
        .filter_by(status='published')
        .filter_by()
    )
    # SQLAlchemy explicit join to avoid ambiguity
    from models.taxonomies import PostTag
    posts = (
        Post.query.join(PostTag, PostTag.post_id == Post.id)
        .filter(PostTag.tag_id == tag.id, Post.status == 'published')
        .order_by(Post.created_at.desc())
        .all()
    )
    return render_template('tag.html', tag=tag, posts=posts)


