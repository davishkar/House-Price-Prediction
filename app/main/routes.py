import io
from datetime import datetime, timedelta

from flask import (flash, redirect, render_template,
                   request, send_file, url_for)
from flask_login import current_user, login_required
from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.main import main
from app.ml.predictor import predict_price
from app.models import Prediction


@main.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main.route('/dashboard')
@login_required
def dashboard():
    uid   = current_user.id
    total = Prediction.query.filter_by(user_id=uid).count()
    saved = Prediction.query.filter_by(user_id=uid, is_saved=True).count()
    avg_result = db.session.query(func.avg(Prediction.predicted_price)) \
                           .filter_by(user_id=uid).scalar()
    avg_price = avg_result or 0
    recent    = Prediction.query.filter_by(user_id=uid) \
                                .order_by(Prediction.created_at.desc()).limit(5).all()
    return render_template('main/dashboard.html',
                           total=total, avg_price=avg_price,
                           saved=saved, recent=recent)


@main.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    prediction = None
    form_data  = {}

    if request.method == 'POST':
        fd = request.form
        form_data = fd.to_dict()

        area             = float(fd.get('area', 5000))
        bedrooms         = int(fd.get('bedrooms', 3))
        bathrooms        = int(fd.get('bathrooms', 1))
        stories          = int(fd.get('stories', 1))
        mainroad         = fd.get('mainroad', 'no')
        guestroom        = fd.get('guestroom', 'no')
        basement         = fd.get('basement', 'no')
        hotwaterheating  = fd.get('hotwaterheating', 'no')
        airconditioning  = fd.get('airconditioning', 'no')
        parking          = int(fd.get('parking', 0))
        prefarea         = fd.get('prefarea', 'no')
        furnishingstatus = fd.get('furnishingstatus', 'unfurnished')

        price = predict_price(area, bedrooms, bathrooms, stories,
                              mainroad, guestroom, basement, hotwaterheating,
                              airconditioning, parking, prefarea, furnishingstatus)

        p = Prediction(
            user_id=current_user.id,
            area=area, bedrooms=bedrooms, bathrooms=bathrooms, stories=stories,
            mainroad=mainroad, guestroom=guestroom, basement=basement,
            hotwaterheating=hotwaterheating, airconditioning=airconditioning,
            parking=parking, prefarea=prefarea, furnishingstatus=furnishingstatus,
            predicted_price=price,
        )
        db.session.add(p)
        db.session.commit()
        prediction = {'price': price, 'id': p.id}

    return render_template('main/predict.html',
                           prediction=prediction, form_data=form_data)


@main.route('/history')
@login_required
def history():
    page         = request.args.get('page', 1, type=int)
    filter_saved = request.args.get('saved', '')

    query = Prediction.query.filter_by(user_id=current_user.id)
    if filter_saved == '1':
        query = query.filter_by(is_saved=True)

    predictions = query.order_by(Prediction.created_at.desc()) \
                       .paginate(page=page, per_page=10, error_out=False)

    return render_template('main/history.html',
                           predictions=predictions,
                           filter_saved=filter_saved)


@main.route('/toggle-save/<int:pred_id>')
@login_required
def toggle_save(pred_id):
    p = Prediction.query.filter_by(id=pred_id,
                                   user_id=current_user.id).first_or_404()
    p.is_saved = not p.is_saved
    db.session.commit()
    return redirect(request.referrer or url_for('main.history'))


@main.route('/delete-prediction/<int:pred_id>')
@login_required
def delete_prediction(pred_id):
    p = Prediction.query.filter_by(id=pred_id,
                                   user_id=current_user.id).first_or_404()
    db.session.delete(p)
    db.session.commit()
    flash('Prediction deleted.', 'success')
    return redirect(url_for('main.history'))


@main.route('/clear-history')
@login_required
def clear_history():
    Prediction.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash('All prediction history cleared.', 'success')
    return redirect(url_for('main.history'))


@main.route('/analytics')
@login_required
def analytics():
    uid = current_user.id
    by_furnishing = db.session.query(
        Prediction.furnishingstatus,
        func.count(Prediction.id).label('cnt'),
        func.avg(Prediction.predicted_price).label('avg_price'),
    ).filter_by(user_id=uid).group_by(Prediction.furnishingstatus).all()

    thirty_ago = datetime.utcnow() - timedelta(days=30)
    by_date = db.session.query(
        func.date(Prediction.created_at).label('dt'),
        func.count(Prediction.id).label('cnt'),
    ).filter(Prediction.user_id == uid,
             Prediction.created_at >= thirty_ago) \
     .group_by(func.date(Prediction.created_at)).all()

    by_bedrooms = db.session.query(
        Prediction.bedrooms,
        func.avg(Prediction.predicted_price).label('avg_price'),
    ).filter_by(user_id=uid).group_by(Prediction.bedrooms) \
     .order_by(Prediction.bedrooms).all()

    # Serialize for JSON
    furn_data = [(r[0], r[1], float(r[2]) if r[2] else 0) for r in by_furnishing]
    date_data = [(str(r[0]), r[1]) for r in by_date]
    bed_data  = [(r[0], float(r[1]) if r[1] else 0) for r in by_bedrooms]

    return render_template('main/analytics.html',
                           by_furnishing=furn_data,
                           by_date=date_data,
                           by_bedrooms=bed_data)


@main.route('/profile')
@login_required
def profile():
    total = Prediction.query.filter_by(user_id=current_user.id).count()
    saved = Prediction.query.filter_by(user_id=current_user.id, is_saved=True).count()
    return render_template('main/profile.html', total=total, saved=saved)


@main.route('/profile/change-password', methods=['POST'])
@login_required
def change_password():
    old = request.form.get('old_password', '')
    new = request.form.get('new_password', '')
    if not check_password_hash(current_user.password_hash, old):
        flash('Current password is incorrect.', 'error')
    elif len(new) < 6:
        flash('New password must be at least 6 characters.', 'error')
    else:
        current_user.password_hash = generate_password_hash(new)
        db.session.commit()
        flash('Password changed successfully! 🔐', 'success')
    return redirect(url_for('main.profile'))


@main.route('/model-info')
@login_required
def model_info():
    return render_template('main/model_info.html')


@main.route('/download-report/<int:pred_id>')
@login_required
def download_report(pred_id):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)

    p = Prediction.query.filter_by(id=pred_id,
                                   user_id=current_user.id).first_or_404()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            rightMargin=50, leftMargin=50,
                            topMargin=60, bottomMargin=40)
    styles = getSampleStyleSheet()
    orange = colors.HexColor('#ff8c42')
    cream  = colors.HexColor('#fdf6ee')

    title_style = ParagraphStyle('title', parent=styles['Title'],
                                 fontSize=20, textColor=orange, spaceAfter=6)
    sub_style   = ParagraphStyle('sub', parent=styles['Normal'],
                                 fontSize=10, textColor=colors.grey)

    price = p.predicted_price
    if price >= 10_000_000:
        price_str = f'Rs. {price/10_000_000:.2f} Crore  (Rs. {price:,.0f})'
    elif price >= 100_000:
        price_str = f'Rs. {price/100_000:.2f} Lakh  (Rs. {price:,.0f})'
    else:
        price_str = f'Rs. {price:,.0f}'

    rows = [
        ['Feature', 'Value'],
        ['Area',              f'{p.area:,.0f} sq ft'],
        ['Bedrooms',          str(p.bedrooms)],
        ['Bathrooms',         str(p.bathrooms)],
        ['Stories',           str(p.stories)],
        ['Parking Spaces',    str(p.parking)],
        ['Main Road Access',  p.mainroad.capitalize()],
        ['Guest Room',        p.guestroom.capitalize()],
        ['Basement',          p.basement.capitalize()],
        ['Hot Water Heating', p.hotwaterheating.capitalize()],
        ['Air Conditioning',  p.airconditioning.capitalize()],
        ['Preferred Area',    p.prefarea.capitalize()],
        ['Furnishing',        p.furnishingstatus.replace('-', ' ').title()],
    ]
    tbl = Table(rows, colWidths=[220, 220])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',     (0, 0), (-1, 0), orange),
        ('TEXTCOLOR',      (0, 0), (-1, 0), colors.white),
        ('FONTNAME',       (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, cream]),
        ('GRID',           (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
        ('FONTSIZE',       (0, 0), (-1, -1), 11),
        ('PADDING',        (0, 0), (-1, -1), 9),
    ]))

    price_style = ParagraphStyle('price', parent=styles['Heading1'],
                                 fontSize=26, textColor=orange)

    elements = [
        Paragraph('House Price Prediction Report', title_style),
        Paragraph(f'Generated: {p.created_at.strftime("%d %B %Y, %I:%M %p")}  |  '
                  f'User: {current_user.username}', sub_style),
        Spacer(1, 20),
        Paragraph('Property Details', styles['Heading2']),
        Spacer(1, 8),
        tbl,
        Spacer(1, 30),
        Paragraph('Estimated Market Value', styles['Heading2']),
        Spacer(1, 8),
        Paragraph(f'<b>{price_str}</b>', price_style),
        Spacer(1, 20),
        Paragraph('Model: Linear Regression  |  Dataset: Kaggle Housing Dataset',
                  sub_style),
    ]
    doc.build(elements)
    buf.seek(0)
    return send_file(buf, as_attachment=True,
                     download_name=f'house_report_{pred_id}.pdf',
                     mimetype='application/pdf')
