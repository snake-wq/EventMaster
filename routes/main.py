from flask import Blueprint,render_template,request,Response,current_app
from datetime import datetime, timezone
from models import list_events
from utils.security import normalize_dt
from extensions import limiter
main_bp=Blueprint('main',__name__)
CATEGORIES={'conference':{'label':'Конференция','icon':'🎤','color':'blue'},'workshop':{'label':'Воркшоп','icon':'🛠️','color':'purple'},'party':{'label':'Вечеринка','icon':'🎉','color':'pink'},'meetup':{'label':'Митап','icon':'💬','color':'green'},'sport':{'label':'Спорт','icon':'⚽','color':'orange'},'other':{'label':'Другое','icon':'📅','color':'gray'}}
class Pagination:
 def __init__(self,items,page,per,total):
  self.items=items;self.page=page;self.per_page=per;self.total=total;self.pages=max(1,(total+per-1)//per);self.has_prev=page>1;self.has_next=page<self.pages;self.prev_num=page-1;self.next_num=page+1
@main_bp.app_context_processor
def inject_globals():return {'CATEGORIES':CATEGORIES,'base_url':current_app.config['BASE_URL'].rstrip('/')}
@main_bp.route('/')
@limiter.limit('120/minute')
def index():
 page=max(1,request.args.get('page',1,type=int)); category=request.args.get('category','').strip(); search=request.args.get('search','').strip()[:100];status=request.args.get('status','upcoming')
 events=[e for e in list_events() if e.is_published]
 if category in CATEGORIES:events=[e for e in events if e.category==category]
 if search.casefold():events=[e for e in events if search.casefold() in (e.title+' '+e.description+' '+e.location).casefold()]
 now=datetime.now(timezone.utc)
 if status=='upcoming':events=[e for e in events if normalize_dt(e.start_date)>now]
 elif status=='ongoing':events=[e for e in events if normalize_dt(e.start_date)<=now and normalize_dt(e.end_date)>=now]
 elif status=='past':events=[e for e in events if normalize_dt(e.end_date)<now]
 events.sort(key=lambda e:normalize_dt(e.start_date));per=current_app.config['EVENTS_PER_PAGE'];total=len(events);pagination=Pagination(events[(page-1)*per:page*per],page,per,total)
 return render_template('index.html',events=pagination.items,pagination=pagination,current_category=category,search=search,status_filter=status)
@main_bp.route('/robots.txt')
def robots():return Response(render_template('robots.txt',sitemap_url=current_app.config['BASE_URL'].rstrip('/')+'/sitemap.xml'),mimetype='text/plain')
@main_bp.route('/sitemap.xml')
def sitemap():
 events=[e for e in list_events() if e.is_published];body=render_template('sitemap.xml',events=events,base_url=current_app.config['BASE_URL'].rstrip('/'),now=datetime.now(timezone.utc).strftime('%Y-%m-%d'));return Response(body,mimetype='application/xml')
@main_bp.app_errorhandler(404)
def not_found(e):return render_template('errors/404.html'),404
@main_bp.app_errorhandler(500)
def server_error(e):return render_template('errors/500.html'),500
