from datetime import datetime, timezone
from types import SimpleNamespace
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from firebase_store import get_doc, find, all_docs, save, delete, new_id
from utils.security import normalize_dt

class User(UserMixin):
    def __init__(self, data):
        self.id=str(data.get("id","")); self.email=data.get("email","")
        self.name=data.get("name",""); self.password_hash=data.get("password_hash","")
        self.is_active_flag=data.get("is_active_flag",True)
    @property
    def is_active(self): return self.is_active_flag
    def set_password(self,password): self.password_hash=generate_password_hash(password,method="pbkdf2:sha256:600000")
    def check_password(self,password): return check_password_hash(self.password_hash,password)
    def save(self): save("users",self.id,self.__dict__)
    @classmethod
    def get(cls, uid):
        data=get_doc("users",uid)
        return cls(data) if data else None
    @classmethod
    def by_email(cls,email):
        matches=find("users","email",email,limit=1)
        return cls(matches[0]) if matches else None
    @classmethod
    def create(cls,email,name,password):
        uid=new_id("users"); u=cls({"id":uid,"email":email,"name":name,"is_active_flag":True})
        u.set_password(password); u.save(); return u

class Participant(SimpleNamespace):
    pass
class Event(SimpleNamespace):
    @property
    def participants(self): return ParticipantCollection(self._participants)
    @property
    def participant_count(self): return len(self._participants)
    @property
    def is_full(self): return self.max_participants>0 and self.participant_count>=self.max_participants
    @property
    def status(self):
        now=datetime.now(timezone.utc)
        start=normalize_dt(self.start_date)
        end=normalize_dt(self.end_date)
        if now < start:return "upcoming"
        if start<=now<=end:return "ongoing"
        return "past"
    def to_dict(self):
        return {k:getattr(self,k) for k in ("id","slug","title","description","location","category","start_date","end_date","max_participants","owner_id")}
class ParticipantCollection(list):
    def count(self): return len(self)
def event_from_data(data):
    participants=[Participant(**p) for p in find("registrations","event_id",str(data.get("id")))]
    return Event(**data,_participants=participants)
def get_event_by_slug(slug, published_only=False):
    matches=find("events","slug",slug,limit=1)
    if not matches:return None
    d=matches[0]
    if published_only and not d.get("is_published",True):return None
    return event_from_data(d)
def list_events():
    return [event_from_data(d) for d in all_docs("events")]
def save_event(event):
    data=dict(event.__dict__); data.pop("_participants",None)
    save("events",str(event.id),data)
def create_event(data):
    eid=new_id("events"); data.update({"id":eid,"is_published":True,"created_at":datetime.utcnow(),"updated_at":datetime.utcnow()})
    save("events",eid,data); return event_from_data(data)
def delete_event(eid):
    for p in find("registrations","event_id",str(eid)): delete("registrations",p["id"])
    delete("events",eid)
def registration_for_user_event(user_id,event_id):
    matches=find("registrations","user_id",str(user_id),limit=500)
    return next((r for r in matches if str(r.get("event_id"))==str(event_id)),None)
def register_participant(event_id,user):
    # Re-check duplicate and capacity against the current data before writing.
    if registration_for_user_event(user.id,event_id): return False, "duplicate"
    event_data=get_doc("events",str(event_id))
    if not event_data: return False, "missing"
    event=event_from_data(event_data)
    if event.is_full: return False, "full"
    pid=new_id("registrations")
    save("registrations",pid,{"id":pid,"event_id":str(event_id),"user_id":str(user.id),"name":user.name,"email":user.email,"registered_at":datetime.now(timezone.utc)})
    return True, "ok"
def registrations_for_user(user_id):
    matches=find("registrations","user_id",str(user_id),limit=500)
    results=[]
    for registration in matches:
        event_data=get_doc("events",registration.get("event_id"))
        if event_data:
            event=event_from_data(event_data)
            event.registration_id=registration.get("id")
            results.append(event)
    results.sort(key=lambda e:normalize_dt(e.start_date))
    return results
def delete_participant(pid): delete("registrations",pid)
def participant_by_id(pid):
    d=get_doc("registrations",pid)
    return Participant(**d) if d else None
