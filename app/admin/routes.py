from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from functools import wraps
from sqlalchemy import func

from app import db
from app.admin import admin
from app.models import Prediction, User


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin.route('/')
@admin.route('/dashboard')
@login_required
@admin_required
def dashboard():
    from datetime import datetime
    total_users       = User.query.count()
    total_predictions = Prediction.query.count()
    today             = datetime.utcnow().date()
    today_preds       = Prediction.query.filter(
                            func.date(Prediction.created_at) == today).count()
    user_stats = db.session.query(
        User.id, User.username, User.email, User.role, User.created_at,
        func.count(Prediction.id).label('pred_count'),
    ).outerjoin(Prediction).group_by(User.id).all()

    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_predictions=total_predictions,
                           user_stats=user_stats,
                           today_preds=today_preds)


@admin.route('/delete-user/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", 'error')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User "{user.username}" deleted.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin.route('/toggle-admin/<int:user_id>')
@login_required
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id != current_user.id:
        user.role = 'user' if user.role == 'admin' else 'admin'
        db.session.commit()
        flash(f'Role updated for {user.username}.', 'success')
    return redirect(url_for('admin.dashboard'))
