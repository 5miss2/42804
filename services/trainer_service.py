from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Trainer, PrivateLessonBooking, Member, ConsumptionRecord
from config import Config

class TrainerService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_trainer(self, name: str, phone: str, email: str = None,
                       gender: str = None, level: str = None,
                       hourly_rate: float = None, specialty: str = None,
                       bio: str = None) -> Trainer:
        existing_trainer = self.db.query(Trainer).filter(
            Trainer.phone == phone
        ).first()
        
        if existing_trainer:
            raise ValueError(f"手机号 {phone} 已被注册")
        
        if level and level not in Config.TRAINER_LEVELS:
            raise ValueError(f"教练等级 {level} 不存在")
        
        if level and not hourly_rate:
            hourly_rate = Config.TRAINER_LEVELS[level]['hourly_rate']
        elif not hourly_rate:
            raise ValueError("时薪不能为空")
        
        trainer = Trainer(
            name=name,
            phone=phone,
            email=email,
            gender=gender,
            level=level,
            hourly_rate=hourly_rate,
            specialty=specialty,
            bio=bio,
            status='active'
        )
        
        self.db.add(trainer)
        self.db.commit()
        self.db.refresh(trainer)
        
        return trainer
    
    def get_trainer_by_id(self, trainer_id: int) -> Trainer:
        return self.db.query(Trainer).filter(Trainer.id == trainer_id).first()
    
    def get_trainer_by_phone(self, phone: str) -> Trainer:
        return self.db.query(Trainer).filter(Trainer.phone == phone).first()
    
    def get_all_trainers(self, status: str = None, level: str = None) -> list:
        query = self.db.query(Trainer)
        
        if status:
            query = query.filter(Trainer.status == status)
        
        if level:
            query = query.filter(Trainer.level == level)
        
        return query.all()
    
    def update_trainer(self, trainer_id: int, **kwargs) -> Trainer:
        trainer = self.get_trainer_by_id(trainer_id)
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        allowed_fields = ['name', 'email', 'gender', 'level', 'hourly_rate',
                         'specialty', 'bio', 'status']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                if key == 'level' and value not in Config.TRAINER_LEVELS:
                    raise ValueError(f"教练等级 {value} 不存在")
                setattr(trainer, key, value)
        
        self.db.commit()
        self.db.refresh(trainer)
        
        return trainer
    
    def delete_trainer(self, trainer_id: int) -> bool:
        trainer = self.get_trainer_by_id(trainer_id)
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        active_bookings = self.db.query(PrivateLessonBooking).filter(
            PrivateLessonBooking.trainer_id == trainer_id,
            PrivateLessonBooking.status == 'confirmed',
            PrivateLessonBooking.lesson_date >= datetime.now()
        ).all()
        
        if active_bookings:
            raise ValueError(f"教练 {trainer.name} 有未完成的课程预约，无法删除")
        
        trainer.status = 'inactive'
        self.db.commit()
        
        return True
    
    def check_trainer_availability(self, trainer_id: int, lesson_date: datetime,
                                   start_time: str, end_time: str) -> bool:
        trainer = self.get_trainer_by_id(trainer_id)
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        if trainer.status != 'active':
            raise ValueError(f"教练 {trainer.name} 不在职")
        
        overlapping_bookings = self.db.query(PrivateLessonBooking).filter(
            PrivateLessonBooking.trainer_id == trainer_id,
            PrivateLessonBooking.lesson_date == lesson_date,
            PrivateLessonBooking.status == 'confirmed',
            ((PrivateLessonBooking.start_time < end_time) & 
             (PrivateLessonBooking.end_time > start_time))
        ).first()
        
        return overlapping_bookings is None
    
    def create_private_lesson(self, member_id: int, trainer_id: int,
                              lesson_date: datetime, start_time: str,
                              end_time: str, duration: int = 60,
                              notes: str = None) -> PrivateLessonBooking:
        member = self.db.query(Member).filter(Member.id == member_id).first()
        trainer = self.get_trainer_by_id(trainer_id)
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        if member.status != 'active':
            raise ValueError(f"会员 {member.name} 已失效")
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        if not self.check_trainer_availability(trainer_id, lesson_date, start_time, end_time):
            raise ValueError(f"教练 {trainer.name} 在该时间已有课程安排")
        
        price = trainer.hourly_rate * (duration / 60)
        
        booking = PrivateLessonBooking(
            member_id=member_id,
            trainer_id=trainer_id,
            lesson_date=lesson_date,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            price=price,
            notes=notes,
            status='confirmed',
            attendance_status='pending'
        )
        
        self.db.add(booking)
        
        consumption = ConsumptionRecord(
            member_id=member_id,
            consumption_type='private_lesson',
            description=f"私教课程 - {trainer.name}",
            amount=price,
            related_type='private_lesson'
        )
        
        self.db.add(consumption)
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
    def cancel_private_lesson(self, booking_id: int) -> bool:
        booking = self.db.query(PrivateLessonBooking).filter(
            PrivateLessonBooking.id == booking_id
        ).first()
        
        if not booking:
            raise ValueError(f"预约 ID {booking_id} 不存在")
        
        if booking.status == 'cancelled':
            raise ValueError(f"预约已取消")
        
        booking.status = 'cancelled'
        self.db.commit()
        
        return True
    
    def get_trainer_bookings(self, trainer_id: int, status: str = None,
                             start_date: datetime = None, end_date: datetime = None) -> list:
        query = self.db.query(PrivateLessonBooking).filter(
            PrivateLessonBooking.trainer_id == trainer_id
        )
        
        if status:
            query = query.filter(PrivateLessonBooking.status == status)
        
        if start_date:
            query = query.filter(PrivateLessonBooking.lesson_date >= start_date)
        
        if end_date:
            query = query.filter(PrivateLessonBooking.lesson_date <= end_date)
        
        return query.order_by(PrivateLessonBooking.lesson_date, 
                              PrivateLessonBooking.start_time).all()
    
    def get_member_private_lessons(self, member_id: int, status: str = None) -> list:
        query = self.db.query(PrivateLessonBooking).filter(
            PrivateLessonBooking.member_id == member_id
        )
        
        if status:
            query = query.filter(PrivateLessonBooking.status == status)
        
        return query.order_by(PrivateLessonBooking.lesson_date.desc()).all()
    
    def mark_attendance(self, booking_id: int, attendance_status: str) -> PrivateLessonBooking:
        booking = self.db.query(PrivateLessonBooking).filter(
            PrivateLessonBooking.id == booking_id
        ).first()
        
        if not booking:
            raise ValueError(f"预约 ID {booking_id} 不存在")
        
        if attendance_status not in ['present', 'absent']:
            raise ValueError(f"考勤状态无效，只能是 'present' 或 'absent'")
        
        booking.attendance_status = attendance_status
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
