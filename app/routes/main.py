"""
Main application routes (home, rules, about)
"""
from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Homepage - minimalist with title and start game button"""
    return render_template('index.html')


@main_bp.route('/rules')
def rules():
    """Bridge rules and tutorial page"""
    return render_template('rules.html')


@main_bp.route('/about')
def about():
    """About the application"""
    return render_template('about.html')
