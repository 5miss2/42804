from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Member(Base):
    __tablename__ = 'members'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    email = Column(String(100))
    gender = Column(String(10))
    birthday = Column(DateTime)
    address = Column(Text)
    join_date = Column(DateTime, default=datetime.now)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    memberships = relationship("Membership", back_populates="member")
    attendance = relationship("Attendance", back_populates="member")
    class_bookings = relationship("ClassBooking", back_populates="member")
    private_lesson_bookings = relationship("PrivateLessonBooking", back_populates="member")
    consumption_records = relationship("ConsumptionRecord", back_populates="member")
    
    def __repr__(self):
        return f"<Member {self.name}>"

class Membership(Base):
    __tablename__ = 'memberships'
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey('members.id'), nullable=False)
    membership_type = Column(String(50), nullable=False)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime, nullable=False)
    total_classes = Column(Integer, default=0)
    remaining_classes = Column(Integer, default=0)
    price = Column(Float, nullable=False)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    member = relationship("Member", back_populates="memberships")
    
    def __repr__(self):
        return f"<Membership {self.membership_type} for {self.member_id}>"

class Trainer(Base):
    __tablename__ = 'trainers'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    email = Column(String(100))
    gender = Column(String(10))
    level = Column(String(20), nullable=False)
    hourly_rate = Column(Float, nullable=False)
    specialty = Column(Text)
    bio = Column(Text)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    classes = relationship("GymClass", back_populates="trainer")
    private_lessons = relationship("PrivateLessonBooking", back_populates="trainer")
    
    def __repr__(self):
        return f"<Trainer {self.name}>"

class GymClass(Base):
    __tablename__ = 'classes'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    trainer_id = Column(Integer, ForeignKey('trainers.id'), nullable=False)
    class_type = Column(String(50))
    class_level = Column(String(20), default='all_levels')
    description = Column(Text)
    duration = Column(Integer, nullable=False)
    max_participants = Column(Integer, nullable=False)
    current_participants = Column(Integer, default=0)
    price = Column(Float, default=0.0)
    is_free = Column(Integer, default=1)
    class_date = Column(DateTime, nullable=False)
    class_time = Column(String(20), nullable=False)
    location = Column(String(100))
    status = Column(String(20), default='scheduled')
    waitlist_enabled = Column(Integer, default=0)
    max_waitlist = Column(Integer, default=10)
    current_waitlist = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    trainer = relationship("Trainer", back_populates="classes")
    bookings = relationship("ClassBooking", back_populates="gym_class")
    
    def __repr__(self):
        return f"<GymClass {self.name}>"
    
    @property
    def available_spots(self):
        return self.max_participants - self.current_participants
    
    @property
    def is_full(self):
        return self.current_participants >= self.max_participants
    
    @property
    def waitlist_available(self):
        return self.waitlist_enabled and self.current_waitlist < self.max_waitlist

class ClassBooking(Base):
    __tablename__ = 'class_bookings'
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey('members.id'), nullable=False)
    class_id = Column(Integer, ForeignKey('classes.id'), nullable=False)
    booking_date = Column(DateTime, default=datetime.now)
    status = Column(String(20), default='confirmed')
    attendance_status = Column(String(20), default='pending')
    is_on_waitlist = Column(Integer, default=0)
    waitlist_position = Column(Integer, default=0)
    cancellation_reason = Column(Text)
    cancelled_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    member = relationship("Member", back_populates="class_bookings")
    gym_class = relationship("GymClass", back_populates="bookings")
    
    def __repr__(self):
        return f"<ClassBooking {self.id}>"

class PrivateLessonBooking(Base):
    __tablename__ = 'private_lesson_bookings'
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey('members.id'), nullable=False)
    trainer_id = Column(Integer, ForeignKey('trainers.id'), nullable=False)
    lesson_date = Column(DateTime, nullable=False)
    start_time = Column(String(20), nullable=False)
    end_time = Column(String(20), nullable=False)
    duration = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    notes = Column(Text)
    status = Column(String(20), default='confirmed')
    attendance_status = Column(String(20), default='pending')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    member = relationship("Member", back_populates="private_lesson_bookings")
    trainer = relationship("Trainer", back_populates="private_lessons")
    
    def __repr__(self):
        return f"<PrivateLessonBooking {self.id}>"

class Equipment(Base):
    __tablename__ = 'equipment'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    type = Column(String(50))
    brand = Column(String(100))
    model = Column(String(100))
    purchase_date = Column(DateTime)
    purchase_price = Column(Float)
    location = Column(String(100))
    status = Column(String(20), default='available')
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    repairs = relationship("EquipmentRepair", back_populates="equipment")
    
    def __repr__(self):
        return f"<Equipment {self.name}>"

class EquipmentRepair(Base):
    __tablename__ = 'equipment_repairs'
    
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey('equipment.id'), nullable=False)
    report_date = Column(DateTime, default=datetime.now)
    description = Column(Text, nullable=False)
    severity = Column(String(20), default='minor')
    reported_by = Column(String(100))
    status = Column(String(20), default='reported')
    estimated_cost = Column(Float)
    actual_cost = Column(Float)
    start_date = Column(DateTime)
    completion_date = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    equipment = relationship("Equipment", back_populates="repairs")
    
    def __repr__(self):
        return f"<EquipmentRepair {self.id}>"

class Attendance(Base):
    __tablename__ = 'attendance'
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey('members.id'), nullable=False)
    check_in_time = Column(DateTime, default=datetime.now)
    check_out_time = Column(DateTime)
    duration = Column(Integer)
    location = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    member = relationship("Member", back_populates="attendance")
    
    def __repr__(self):
        return f"<Attendance {self.member_id} at {self.check_in_time}>"

class ConsumptionRecord(Base):
    __tablename__ = 'consumption_records'
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey('members.id'), nullable=False)
    consumption_type = Column(String(50), nullable=False)
    description = Column(Text)
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50))
    transaction_date = Column(DateTime, default=datetime.now)
    related_id = Column(Integer)
    related_type = Column(String(50))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    member = relationship("Member", back_populates="consumption_records")
    
    def __repr__(self):
        return f"<ConsumptionRecord {self.id} - {self.amount}>"

class Reminder(Base):
    __tablename__ = 'reminders'
    
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey('members.id'), nullable=False)
    reminder_type = Column(String(50), nullable=False)
    reminder_date = Column(DateTime, nullable=False)
    description = Column(Text)
    status = Column(String(20), default='pending')
    sent_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def __repr__(self):
        return f"<Reminder {self.id} - {self.reminder_type}>"
