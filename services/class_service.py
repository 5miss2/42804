from datetime import datetime
from sqlalchemy.orm import Session
from models import GymClass, ClassBooking, Member, Trainer
from config import Config

class ClassService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_class(self, name: str, trainer_id: int, description: str = None,
                     duration: int = 60, max_participants: int = 20,
                     class_date: datetime = None, class_time: str = None,
                     location: str = None) -> GymClass:
        trainer = self.db.query(Trainer).filter(Trainer.id == trainer_id).first()
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        if trainer.status != 'active':
            raise ValueError(f"教练 {trainer.name} 不在职")
        
        if class_date is None:
            raise ValueError("课程日期不能为空")
        
        if class_time is None:
            raise ValueError("课程时间不能为空")
        
        existing_classes = self.db.query(GymClass).filter(
            GymClass.trainer_id == trainer_id,
            GymClass.class_date == class_date,
            GymClass.class_time == class_time,
            GymClass.status != 'cancelled'
        ).first()
        
        if existing_classes:
            raise ValueError(f"教练 {trainer.name} 在该时间已有课程安排")
        
        gym_class = GymClass(
            name=name,
            trainer_id=trainer_id,
            description=description,
            duration=duration,
            max_participants=max_participants,
            current_participants=0,
            class_date=class_date,
            class_time=class_time,
            location=location,
            status='scheduled'
        )
        
        self.db.add(gym_class)
        self.db.commit()
        self.db.refresh(gym_class)
        
        return gym_class
    
    def get_class_by_id(self, class_id: int) -> GymClass:
        return self.db.query(GymClass).filter(GymClass.id == class_id).first()
    
    def get_all_classes(self, status: str = None, trainer_id: int = None,
                        start_date: datetime = None, end_date: datetime = None) -> list:
        query = self.db.query(GymClass)
        
        if status:
            query = query.filter(GymClass.status == status)
        
        if trainer_id:
            query = query.filter(GymClass.trainer_id == trainer_id)
        
        if start_date:
            query = query.filter(GymClass.class_date >= start_date)
        
        if end_date:
            query = query.filter(GymClass.class_date <= end_date)
        
        return query.order_by(GymClass.class_date, GymClass.class_time).all()
    
    def update_class(self, class_id: int, **kwargs) -> GymClass:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        allowed_fields = ['name', 'description', 'duration', 'max_participants',
                         'class_date', 'class_time', 'location', 'status']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(gym_class, key, value)
        
        self.db.commit()
        self.db.refresh(gym_class)
        
        return gym_class
    
    def cancel_class(self, class_id: int) -> bool:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        if gym_class.status == 'cancelled':
            raise ValueError(f"课程已取消")
        
        gym_class.status = 'cancelled'
        
        bookings = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id,
            ClassBooking.status == 'confirmed'
        ).all()
        
        for booking in bookings:
            booking.status = 'cancelled'
        
        self.db.commit()
        
        return True
    
    def book_class(self, member_id: int, class_id: int) -> ClassBooking:
        member = self.db.query(Member).filter(Member.id == member_id).first()
        gym_class = self.get_class_by_id(class_id)
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        if member.status != 'active':
            raise ValueError(f"会员 {member.name} 已失效")
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        if gym_class.status != 'scheduled':
            raise ValueError(f"课程 {gym_class.name} 不可预约")
        
        if gym_class.current_participants >= gym_class.max_participants:
            raise ValueError(f"课程 {gym_class.name} 已报满")
        
        existing_booking = self.db.query(ClassBooking).filter(
            ClassBooking.member_id == member_id,
            ClassBooking.class_id == class_id,
            ClassBooking.status == 'confirmed'
        ).first()
        
        if existing_booking:
            raise ValueError(f"您已预约该课程")
        
        booking = ClassBooking(
            member_id=member_id,
            class_id=class_id,
            status='confirmed',
            attendance_status='pending'
        )
        
        self.db.add(booking)
        gym_class.current_participants += 1
        
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
    def cancel_booking(self, booking_id: int) -> bool:
        booking = self.db.query(ClassBooking).filter(
            ClassBooking.id == booking_id
        ).first()
        
        if not booking:
            raise ValueError(f"预约 ID {booking_id} 不存在")
        
        if booking.status == 'cancelled':
            raise ValueError(f"预约已取消")
        
        booking.status = 'cancelled'
        
        gym_class = booking.gym_class
        if gym_class:
            gym_class.current_participants -= 1
        
        self.db.commit()
        
        return True
    
    def get_member_bookings(self, member_id: int, status: str = None) -> list:
        query = self.db.query(ClassBooking).filter(
            ClassBooking.member_id == member_id
        )
        
        if status:
            query = query.filter(ClassBooking.status == status)
        
        return query.order_by(ClassBooking.booking_date.desc()).all()
    
    def get_class_bookings(self, class_id: int, status: str = None) -> list:
        query = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id
        )
        
        if status:
            query = query.filter(ClassBooking.status == status)
        
        return query.all()
    
    def mark_attendance(self, booking_id: int, attendance_status: str) -> ClassBooking:
        booking = self.db.query(ClassBooking).filter(
            ClassBooking.id == booking_id
        ).first()
        
        if not booking:
            raise ValueError(f"预约 ID {booking_id} 不存在")
        
        if attendance_status not in ['present', 'absent']:
            raise ValueError(f"考勤状态无效，只能是 'present' 或 'absent'")
        
        booking.attendance_status = attendance_status
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
