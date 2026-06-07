from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app.models import User, WorkerProfile, Order, WorkerSchedule
from app.schemas import WorkerProfileOut, OrderOut, ScheduleOut, ScheduleBase, RatingDistributionOut

router = APIRouter(prefix="/worker", tags=["Worker"])

@router.get("/profile", response_model=WorkerProfileOut)
def get_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@router.put("/profile", response_model=WorkerProfileOut)
def update_profile(data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    for k, v in data.items():
        if hasattr(profile, k):
            setattr(profile, k, v)
    db.commit()
    db.refresh(profile)
    return profile

@router.get("/orders", response_model=List[OrderOut])
def worker_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Order).filter(Order.worker_id == current_user.id).order_by(Order.created_at.desc()).all()

@router.post("/orders/{order_id}/accept", response_model=OrderOut)
def accept_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    order = db.query(Order).filter(Order.id == order_id, Order.worker_id == current_user.id, Order.status == "assigned").first()
    if not order:
        raise HTTPException(status_code=400, detail="Order not available")
    order.status = "accepted"
    db.commit()
    db.refresh(order)
    return order

@router.post("/orders/{order_id}/start", response_model=OrderOut)
def start_service(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    order = db.query(Order).filter(Order.id == order_id, Order.worker_id == current_user.id, Order.status == "accepted").first()
    if not order:
        raise HTTPException(status_code=400, detail="Order not available")
    order.status = "in_service"
    db.commit()
    db.refresh(order)
    return order

@router.post("/orders/{order_id}/complete", response_model=OrderOut)
def complete_service(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    order = db.query(Order).filter(Order.id == order_id, Order.worker_id == current_user.id, Order.status == "in_service").first()
    if not order:
        raise HTTPException(status_code=400, detail="Order not available")
    order.status = "completed"
    db.commit()
    db.refresh(order)
    return order

@router.get("/schedules", response_model=List[ScheduleOut])
def get_schedules(db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    return db.query(WorkerSchedule).filter(WorkerSchedule.worker_id == current_user.id).order_by(WorkerSchedule.work_date).all()

@router.post("/schedules", response_model=ScheduleOut)
def add_schedule(data: ScheduleBase, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    s = WorkerSchedule(worker_id=current_user.id, work_date=data.work_date, start_time=data.start_time, end_time=data.end_time, is_available=data.is_available)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

@router.put("/schedules/{sid}", response_model=ScheduleOut)
def update_schedule(sid: int, data: ScheduleBase, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    s = db.query(WorkerSchedule).filter(WorkerSchedule.id == sid, WorkerSchedule.worker_id == current_user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Schedule not found")
    s.work_date = data.work_date
    s.start_time = data.start_time
    s.end_time = data.end_time
    s.is_available = data.is_available
    db.commit()
    db.refresh(s)
    return s

@router.get("/ratings", response_model=RatingDistributionOut)
def get_ratings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    worker_id = current_user.id
    reviewed_orders = db.query(Order).filter(
        Order.worker_id == worker_id,
        Order.rating != None
    ).order_by(Order.created_at.desc()).all()
    review_count = len(reviewed_orders)
    all_ratings = [o.rating for o in reviewed_orders]
    all_attitude = [o.rating_attitude for o in reviewed_orders if o.rating_attitude]
    all_skill = [o.rating_skill for o in reviewed_orders if o.rating_skill]
    all_punctuality = [o.rating_punctuality for o in reviewed_orders if o.rating_punctuality]
    def count_dist(scores):
        dist = [0, 0, 0, 0, 0]
        for s in scores:
            if 1 <= s <= 5:
                dist[s - 1] += 1
        return dist
    recent_reviews = []
    for o in reviewed_orders[:10]:
        recent_reviews.append({
            "order_id": o.id,
            "order_no": o.order_no,
            "rating": o.rating,
            "rating_attitude": o.rating_attitude,
            "rating_skill": o.rating_skill,
            "rating_punctuality": o.rating_punctuality,
            "review": o.review,
            "created_at": o.created_at
        })
    return {
        "avg_rating": sum(all_ratings) / len(all_ratings) if all_ratings else 5.0,
        "avg_attitude": sum(all_attitude) / len(all_attitude) if all_attitude else 5.0,
        "avg_skill": sum(all_skill) / len(all_skill) if all_skill else 5.0,
        "avg_punctuality": sum(all_punctuality) / len(all_punctuality) if all_punctuality else 5.0,
        "review_count": review_count,
        "attitude_dist": count_dist(all_attitude),
        "skill_dist": count_dist(all_skill),
        "punctuality_dist": count_dist(all_punctuality),
        "recent_reviews": recent_reviews
    }

@router.get("/ratings/{wid}", response_model=RatingDistributionOut)
def get_worker_ratings(wid: int, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    reviewed_orders = db.query(Order).filter(
        Order.worker_id == wid,
        Order.rating != None
    ).order_by(Order.created_at.desc()).all()
    review_count = len(reviewed_orders)
    all_ratings = [o.rating for o in reviewed_orders]
    all_attitude = [o.rating_attitude for o in reviewed_orders if o.rating_attitude]
    all_skill = [o.rating_skill for o in reviewed_orders if o.rating_skill]
    all_punctuality = [o.rating_punctuality for o in reviewed_orders if o.rating_punctuality]
    def count_dist(scores):
        dist = [0, 0, 0, 0, 0]
        for s in scores:
            if 1 <= s <= 5:
                dist[s - 1] += 1
        return dist
    recent_reviews = []
    for o in reviewed_orders[:10]:
        recent_reviews.append({
            "order_id": o.id,
            "order_no": o.order_no,
            "rating": o.rating,
            "rating_attitude": o.rating_attitude,
            "rating_skill": o.rating_skill,
            "rating_punctuality": o.rating_punctuality,
            "review": o.review,
            "created_at": o.created_at
        })
    return {
        "avg_rating": sum(all_ratings) / len(all_ratings) if all_ratings else 5.0,
        "avg_attitude": sum(all_attitude) / len(all_attitude) if all_attitude else 5.0,
        "avg_skill": sum(all_skill) / len(all_skill) if all_skill else 5.0,
        "avg_punctuality": sum(all_punctuality) / len(all_punctuality) if all_punctuality else 5.0,
        "review_count": review_count,
        "attitude_dist": count_dist(all_attitude),
        "skill_dist": count_dist(all_skill),
        "punctuality_dist": count_dist(all_punctuality),
        "recent_reviews": recent_reviews
    }
