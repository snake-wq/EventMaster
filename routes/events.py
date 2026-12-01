from datetime import datetime, timezone
from flask import Blueprint,render_template,request,redirect,url_for,flash,abort,jsonify
from flask_login import login_required,current_user
from extensions import limiter
from models import get_event_by_slug,list_events,create_event,save_event,delete_event,register_participant,delete_participant,participant_by_id,registration_for_user_event
from firebase_store import find
from utils.security import parse_dt,unique_slug,normalize_dt
from routes.main import CATEGORIES

events_bp=Blueprint('events',__name__)
def _slug_exists(slug): return bool(find('events','slug',slug,limit=1))
def _validate(form):
    errors=[]; title=(form.get('title') or '').strip(); desc=(form.get('description') or '').strip(); loc=(form.get('location') or '').strip(); category=form.get('category','other'); start=parse_dt(form.get('start_date','')); end=parse_dt(form.get('end_date',''))
    try: cap=max(0,int(form.get('max_participants','0'))); cap=min(cap,100000)
    except (ValueError,TypeError):cap=0;errors.append('Некорректный лимит участников')
    if not title or len(title)>200:errors.append('Название обязательно и должно быть не длиннее 200 символов')
    if len(desc)>5000:errors.append('Описание слишком длинное')
    if len(loc)>300:errors.append('Место слишком длинное')
    if category not in CATEGORIES:errors.append('Неверная категория')
    if not start or not end:errors.append('Укажите даты начала и окончания')
    elif normalize_dt(end)<normalize_dt(start):errors.append('Дата окончания раньше даты начала')
    elif normalize_dt(start)<datetime.now(timezone.utc):errors.append('Нельзя создавать мероприятие в прошлом')
    return errors,dict(title=title,description=desc,location=loc,category=category,start_date=start,end_date=end,max_participants=cap)
@events_bp.route('/events')
def list_route():
    events=[e for e in list_events() if e.is_published]; events.sort(key=lambda e:normalize_dt(e.start_date))
    return render_template('events/list.html',events=events,pagination=None)
@events_bp.route('/my/events')
@login_required
def my_events():
    events=[e for e in list_events() if str(e.owner_id)==str(current_user.id)]; events.sort(key=lambda e:normalize_dt(e.start_date),reverse=True)
    return render_template('events/my.html',events=events)
@events_bp.route('/event/new',methods=['GET','POST'])
@login_required
@limiter.limit('30/hour',methods=['POST'])
def create():
    if request.method=='POST':
        errors,data=_validate(request.form)
        if errors:
            for e in errors:flash(e,'error')
            return render_template('events/create.html',form=request.form),400
        slug=unique_slug(data['title'],_slug_exists); data.update(slug=slug,owner_id=str(current_user.id))
        event=create_event(data); flash('Мероприятие создано!','success');return redirect(url_for('events.detail',slug=event.slug))
    return render_template('events/create.html',form={})
@events_bp.route('/event/<slug>')
def detail(slug):
    event=get_event_by_slug(slug,True)
    if not event:abort(404)
    return render_template('events/detail.html',event=event,is_owner=current_user.is_authenticated and str(event.owner_id)==str(current_user.id),is_registered=current_user.is_authenticated and bool(registration_for_user_event(current_user.id,event.id)))
@events_bp.route('/event/<slug>/register',methods=['POST'])
@login_required
@limiter.limit('10/hour',methods=['POST'])
def register(slug):
    event=get_event_by_slug(slug,True)
    if not event:abort(404)
    if event.status=='past':
        flash('Регистрация недоступна: мероприятие уже завершилось','error')
        return redirect(url_for('events.detail',slug=slug))
    success,reason=register_participant(event.id,current_user)
    if success: flash('Вы зарегистрированы на мероприятие!','success')
    elif reason=='duplicate': flash('Вы уже зарегистрированы на это мероприятие','info')
    elif reason=='full': flash('Регистрация недоступна: мест больше нет','error')
    else: flash('Не удалось зарегистрироваться. Попробуйте ещё раз.','error')
    return redirect(url_for('events.detail',slug=slug))
@events_bp.route('/event/<slug>/withdraw',methods=['POST'])
@login_required
@limiter.limit('10/hour',methods=['POST'])
def withdraw(slug):
    event=get_event_by_slug(slug)
    if not event: abort(404)
    registration=registration_for_user_event(current_user.id,event.id)
    if not registration:
        flash('Вы не зарегистрированы на это мероприятие','info')
    else:
        delete_participant(registration['id'])
        flash('Вы отказались от участия','success')
    return redirect(url_for('events.detail',slug=slug))
@events_bp.route('/event/<slug>/delete',methods=['POST'])
@login_required
def delete(slug):
    event=get_event_by_slug(slug)
    if not event:abort(404)
    if str(event.owner_id)!=str(current_user.id):abort(403)
    delete_event(event.id);flash('Мероприятие удалено','success');return redirect(url_for('events.my_events'))
@events_bp.route('/participant/<pid>/delete',methods=['POST'])
@login_required
def delete_participant_route(pid):
    p=participant_by_id(pid)
    if not p:abort(404)
    event=get_event_by_slug(find('events','id',p.event_id,limit=1)[0].get('slug')) if False else None
    docs=find('events','id',p.event_id,limit=1); event=get_event_by_slug(docs[0]['slug']) if docs else None
    if not event or str(event.owner_id)!=str(current_user.id):abort(403)
    delete_participant(pid);flash('Участник удалён','success');return redirect(url_for('events.detail',slug=event.slug))
@events_bp.route('/api/events')
@limiter.limit('60/minute')
def api_events():
    events=[e for e in list_events() if e.is_published];events.sort(key=lambda e:e.start_date)
    return jsonify({'items':[e.to_dict() for e in events[:50]],'total':len(events)})
