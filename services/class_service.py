from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from models import GymClass, ClassBooking, Member, Trainer
from config import Config

class ClassService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_class(self, name: str, trainer_id: int, class_type: str = None,
                     class_level: str = 'all_levels', description: str = None,
                     duration: int = 60, max_participants: int = 20,
                     price: float = 0.0, is_free: bool = True,
                     class_date: datetime = None, class_time: str = None,
                     location: str = None, waitlist_enabled: bool = False,
                     max_waitlist: int = 10) -> GymClass:
        trainer = self.db.query(Trainer).filter(Trainer.id == trainer_id).first()
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        if trainer.status != 'active':
            raise ValueError(f"教练 {trainer.name} 不在职")
        
        if class_date is None:
            raise ValueError("课程日期不能为空")
        
        if class_time is None:
            raise ValueError("课程时间不能为空")
        
        if class_type and class_type not in Config.CLASS_TYPES:
            raise ValueError(f"课程类型 {class_type} 不存在")
        
        if class_level and class_level not in Config.CLASS_LEVELS:
            raise ValueError(f"课程难度级别 {class_level} 不存在")
        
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
            class_type=class_type,
            class_level=class_level,
            description=description,
            duration=duration,
            max_participants=max_participants,
            current_participants=0,
            price=price,
            is_free=1 if is_free else 0,
            class_date=class_date,
            class_time=class_time,
            location=location,
            status='scheduled',
            waitlist_enabled=1 if waitlist_enabled else 0,
            max_waitlist=max_waitlist,
            current_waitlist=0
        )
        
        self.db.add(gym_class)
        self.db.commit()
        self.db.refresh(gym_class)
        
        return gym_class
    
    def create_batch_classes(self, name: str, trainer_id: int, class_type: str = None,
                             class_level: str = 'all_levels', description: str = None,
                             duration: int = 60, max_participants: int = 20,
                             price: float = 0.0, is_free: bool = True,
                             start_date: datetime = None, end_date: datetime = None,
                             class_time: str = None, days_of_week: list = None,
                             location: str = None, waitlist_enabled: bool = False,
                             max_waitlist: int = 10) -> list:
        if start_date is None:
            raise ValueError("开始日期不能为空")
        
        if end_date is None:
            raise ValueError("结束日期不能为空")
        
        if class_time is None:
            raise ValueError("课程时间不能为空")
        
        if days_of_week is None or len(days_of_week) == 0:
            raise ValueError("请选择上课的星期几")
        
        if end_date < start_date:
            raise ValueError("结束日期不能早于开始日期")
        
        created_classes = []
        current_date = start_date
        
        while current_date <= end_date:
            if current_date.weekday() in days_of_week:
                try:
                    gym_class = self.create_class(
                        name=name,
                        trainer_id=trainer_id,
                        class_type=class_type,
                        class_level=class_level,
                        description=description,
                        duration=duration,
                        max_participants=max_participants,
                        price=price,
                        is_free=is_free,
                        class_date=current_date,
                        class_time=class_time,
                        location=location,
                        waitlist_enabled=waitlist_enabled,
                        max_waitlist=max_waitlist
                    )
                    created_classes.append(gym_class)
                except ValueError as e:
                    print(f"  跳过 {current_date.strftime('%Y-%m-%d')}: {e}")
            
            current_date += timedelta(days=1)
        
        return created_classes
    
    def get_class_by_id(self, class_id: int) -> GymClass:
        return self.db.query(GymClass).filter(GymClass.id == class_id).first()
    
    def get_all_classes(self, status: str = None, trainer_id: int = None,
                        class_type: str = None, class_level: str = None,
                        start_date: datetime = None, end_date: datetime = None,
                        is_free: bool = None, is_full: bool = None) -> list:
        query = self.db.query(GymClass)
        
        if status:
            query = query.filter(GymClass.status == status)
        
        if trainer_id:
            query = query.filter(GymClass.trainer_id == trainer_id)
        
        if class_type:
            query = query.filter(GymClass.class_type == class_type)
        
        if class_level:
            query = query.filter(GymClass.class_level == class_level)
        
        if start_date:
            query = query.filter(GymClass.class_date >= start_date)
        
        if end_date:
            query = query.filter(GymClass.class_date <= end_date)
        
        if is_free is not None:
            query = query.filter(GymClass.is_free == (1 if is_free else 0))
        
        if is_full is not None:
            if is_full:
                query = query.filter(GymClass.current_participants >= GymClass.max_participants)
            else:
                query = query.filter(GymClass.current_participants < GymClass.max_participants)
        
        return query.order_by(GymClass.class_date, GymClass.class_time).all()
    
    def search_classes(self, keyword: str = None, class_type: str = None,
                       class_level: str = None, trainer_id: int = None,
                       start_date: datetime = None, end_date: datetime = None,
                       min_price: float = None, max_price: float = None,
                       is_full: bool = None) -> list:
        query = self.db.query(GymClass).filter(GymClass.status == 'scheduled')
        
        if keyword:
            keyword = f"%{keyword}%"
            query = query.filter(
                (GymClass.name.like(keyword)) |
                (GymClass.description.like(keyword))
            )
        
        if class_type:
            query = query.filter(GymClass.class_type == class_type)
        
        if class_level:
            query = query.filter(GymClass.class_level == class_level)
        
        if trainer_id:
            query = query.filter(GymClass.trainer_id == trainer_id)
        
        if start_date:
            query = query.filter(GymClass.class_date >= start_date)
        
        if end_date:
            query = query.filter(GymClass.class_date <= end_date)
        
        if min_price is not None:
            query = query.filter(GymClass.price >= min_price)
        
        if max_price is not None:
            query = query.filter(GymClass.price <= max_price)
        
        if is_full is not None:
            if is_full:
                query = query.filter(GymClass.current_participants >= GymClass.max_participants)
            else:
                query = query.filter(GymClass.current_participants < GymClass.max_participants)
        
        return query.order_by(GymClass.class_date, GymClass.class_time).all()
    
    def update_class(self, class_id: int, **kwargs) -> GymClass:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        allowed_fields = ['name', 'class_type', 'class_level', 'description', 
                         'duration', 'max_participants', 'price', 'is_free',
                         'class_date', 'class_time', 'location', 'status',
                         'waitlist_enabled', 'max_waitlist']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                if key == 'class_type' and value and value not in Config.CLASS_TYPES:
                    raise ValueError(f"课程类型 {value} 不存在")
                if key == 'class_level' and value and value not in Config.CLASS_LEVELS:
                    raise ValueError(f"课程难度级别 {value} 不存在")
                if key == 'is_free' and isinstance(value, bool):
                    value = 1 if value else 0
                if key == 'waitlist_enabled' and isinstance(value, bool):
                    value = 1 if value else 0
                setattr(gym_class, key, value)
        
        self.db.commit()
        self.db.refresh(gym_class)
        
        return gym_class
    
    def cancel_class(self, class_id: int, reason: str = None) -> bool:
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
            booking.cancellation_reason = reason
            booking.cancelled_at = datetime.now()
        
        waitlist_bookings = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id,
            ClassBooking.is_on_waitlist == 1
        ).all()
        
        for booking in waitlist_bookings:
            booking.status = 'cancelled'
            booking.cancellation_reason = reason
            booking.cancelled_at = datetime.now()
        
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
        
        existing_booking = self.db.query(ClassBooking).filter(
            ClassBooking.member_id == member_id,
            ClassBooking.class_id == class_id,
            ClassBooking.status.in_(['confirmed', 'pending'])
        ).first()
        
        if existing_booking:
            if existing_booking.is_on_waitlist:
                raise ValueError(f"您已在该课程的等待列表中")
            else:
                raise ValueError(f"您已预约该课程")
        
        if gym_class.is_full:
            if gym_class.waitlist_enabled and gym_class.waitlist_available:
                return self._add_to_waitlist(member_id, class_id)
            else:
                raise ValueError(f"课程 {gym_class.name} 已报满，且等待列表不可用")
        
        booking = ClassBooking(
            member_id=member_id,
            class_id=class_id,
            status='confirmed',
            attendance_status='pending',
            is_on_waitlist=0,
            waitlist_position=0
        )
        
        self.db.add(booking)
        gym_class.current_participants += 1
        
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
    def _add_to_waitlist(self, member_id: int, class_id: int) -> ClassBooking:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class.waitlist_enabled:
            raise ValueError(f"该课程未启用等待列表")
        
        if gym_class.current_waitlist >= gym_class.max_waitlist:
            raise ValueError(f"等待列表已满")
        
        waitlist_bookings = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id,
            ClassBooking.is_on_waitlist == 1,
            ClassBooking.status == 'confirmed'
        ).order_by(ClassBooking.booking_date).all()
        
        waitlist_position = len(waitlist_bookings) + 1
        
        booking = ClassBooking(
            member_id=member_id,
            class_id=class_id,
            status='confirmed',
            attendance_status='pending',
            is_on_waitlist=1,
            waitlist_position=waitlist_position
        )
        
        self.db.add(booking)
        gym_class.current_waitlist += 1
        
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
    def cancel_booking(self, booking_id: int, reason: str = None) -> bool:
        booking = self.db.query(ClassBooking).filter(
            ClassBooking.id == booking_id
        ).first()
        
        if not booking:
            raise ValueError(f"预约 ID {booking_id} 不存在")
        
        if booking.status == 'cancelled':
            raise ValueError(f"预约已取消")
        
        gym_class = booking.gym_class
        
        if gym_class:
            class_datetime = datetime.combine(
                gym_class.class_date.date(),
                datetime.strptime(gym_class.class_time, "%H:%M").time()
            )
            
            minutes_until_class = (class_datetime - datetime.now()).total_seconds() / 60
            
            if minutes_until_class < Config.BOOKING_CANCELLATION_LIMIT:
                hours = Config.BOOKING_CANCELLATION_LIMIT // 60
                raise ValueError(f"课程开始前 {hours} 小时内不能取消预约")
        
        booking.status = 'cancelled'
        booking.cancellation_reason = reason
        booking.cancelled_at = datetime.now()
        
        if gym_class:
            if booking.is_on_waitlist:
                gym_class.current_waitlist -= 1
                self._update_waitlist_positions(class_id=gym_class.id)
            else:
                gym_class.current_participants -= 1
                self._process_waitlist(class_id=gym_class.id)
        
        self.db.commit()
        
        return True
    
    def _update_waitlist_positions(self, class_id: int):
        waitlist_bookings = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id,
            ClassBooking.is_on_waitlist == 1,
            ClassBooking.status == 'confirmed'
        ).order_by(ClassBooking.booking_date).all()
        
        for index, booking in enumerate(waitlist_bookings, 1):
            booking.waitlist_position = index
        
        self.db.commit()
    
    def _process_waitlist(self, class_id: int) -> ClassBooking:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class or not gym_class.waitlist_enabled or gym_class.is_full:
            return None
        
        waitlist_booking = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id,
            ClassBooking.is_on_waitlist == 1,
            ClassBooking.status == 'confirmed'
        ).order_by(ClassBooking.booking_date).first()
        
        if waitlist_booking:
            waitlist_booking.is_on_waitlist = 0
            waitlist_booking.waitlist_position = 0
            gym_class.current_participants += 1
            gym_class.current_waitlist -= 1
            
            self._update_waitlist_positions(class_id=class_id)
            self.db.commit()
            
            return waitlist_booking
        
        return None
    
    def get_member_bookings(self, member_id: int, status: str = None,
                            include_waitlist: bool = True) -> list:
        query = self.db.query(ClassBooking).filter(
            ClassBooking.member_id == member_id
        )
        
        if status:
            query = query.filter(ClassBooking.status == status)
        
        if not include_waitlist:
            query = query.filter(ClassBooking.is_on_waitlist == 0)
        
        return query.order_by(ClassBooking.booking_date.desc()).all()
    
    def get_class_bookings(self, class_id: int, status: str = None,
                           include_waitlist: bool = True) -> list:
        query = self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id
        )
        
        if status:
            query = query.filter(ClassBooking.status == status)
        
        if not include_waitlist:
            query = query.filter(ClassBooking.is_on_waitlist == 0)
        
        return query.order_by(ClassBooking.is_on_waitlist, ClassBooking.waitlist_position).all()
    
    def get_waitlist(self, class_id: int) -> list:
        return self.db.query(ClassBooking).filter(
            ClassBooking.class_id == class_id,
            ClassBooking.is_on_waitlist == 1,
            ClassBooking.status == 'confirmed'
        ).order_by(ClassBooking.waitlist_position).all()
    
    def mark_attendance(self, booking_id: int, attendance_status: str) -> ClassBooking:
        booking = self.db.query(ClassBooking).filter(
            ClassBooking.id == booking_id
        ).first()
        
        if not booking:
            raise ValueError(f"预约 ID {booking_id} 不存在")
        
        if booking.is_on_waitlist:
            raise ValueError(f"该会员在等待列表中，无法标记考勤")
        
        if attendance_status not in ['present', 'absent']:
            raise ValueError(f"考勤状态无效，只能是 'present' 或 'absent'")
        
        booking.attendance_status = attendance_status
        self.db.commit()
        self.db.refresh(booking)
        
        return booking
    
    def mark_class_attendance(self, class_id: int, attendance_list: dict) -> int:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        bookings = self.get_class_bookings(class_id, status='confirmed', include_waitlist=False)
        
        marked_count = 0
        for booking in bookings:
            if booking.member_id in attendance_list:
                attendance_status = attendance_list[booking.member_id]
                if attendance_status in ['present', 'absent']:
                    booking.attendance_status = attendance_status
                    marked_count += 1
        
        self.db.commit()
        
        return marked_count
    
    def get_class_statistics(self, class_id: int) -> dict:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        bookings = self.get_class_bookings(class_id, status='confirmed', include_waitlist=False)
        
        total_bookings = len(bookings)
        present_count = len([b for b in bookings if b.attendance_status == 'present'])
        absent_count = len([b for b in bookings if b.attendance_status == 'absent'])
        pending_count = len([b for b in bookings if b.attendance_status == 'pending'])
        
        waitlist_count = gym_class.current_waitlist
        
        attendance_rate = (present_count / total_bookings * 100) if total_bookings > 0 else 0
        
        return {
            'class_id': gym_class.id,
            'class_name': gym_class.name,
            'max_participants': gym_class.max_participants,
            'current_participants': gym_class.current_participants,
            'available_spots': gym_class.available_spots,
            'is_full': gym_class.is_full,
            'waitlist_enabled': bool(gym_class.waitlist_enabled),
            'waitlist_count': waitlist_count,
            'total_bookings': total_bookings,
            'present_count': present_count,
            'absent_count': absent_count,
            'pending_count': pending_count,
            'attendance_rate': round(attendance_rate, 2)
        }
    
    def get_trainer_class_statistics(self, trainer_id: int,
                                      start_date: datetime = None,
                                      end_date: datetime = None) -> dict:
        trainer = self.db.query(Trainer).filter(Trainer.id == trainer_id).first()
        
        if not trainer:
            raise ValueError(f"教练 ID {trainer_id} 不存在")
        
        query = self.db.query(GymClass).filter(GymClass.trainer_id == trainer_id)
        
        if start_date:
            query = query.filter(GymClass.class_date >= start_date)
        
        if end_date:
            query = query.filter(GymClass.class_date <= end_date)
        
        classes = query.all()
        
        total_classes = len(classes)
        scheduled_classes = len([c for c in classes if c.status == 'scheduled'])
        completed_classes = len([c for c in classes if c.status == 'completed'])
        cancelled_classes = len([c for c in classes if c.status == 'cancelled'])
        
        total_participants = sum([c.current_participants for c in classes])
        total_capacity = sum([c.max_participants for c in classes])
        avg_occupancy = (total_participants / total_capacity * 100) if total_capacity > 0 else 0
        
        all_bookings = []
        for gym_class in classes:
            bookings = self.get_class_bookings(gym_class.id, status='confirmed', include_waitlist=False)
            all_bookings.extend(bookings)
        
        total_bookings = len(all_bookings)
        present_count = len([b for b in all_bookings if b.attendance_status == 'present'])
        attendance_rate = (present_count / total_bookings * 100) if total_bookings > 0 else 0
        
        return {
            'trainer_id': trainer.id,
            'trainer_name': trainer.name,
            'total_classes': total_classes,
            'scheduled_classes': scheduled_classes,
            'completed_classes': completed_classes,
            'cancelled_classes': cancelled_classes,
            'total_participants': total_participants,
            'total_capacity': total_capacity,
            'avg_occupancy_rate': round(avg_occupancy, 2),
            'total_bookings': total_bookings,
            'attendance_rate': round(attendance_rate, 2)
        }
    
    def get_popular_classes(self, start_date: datetime = None,
                            end_date: datetime = None, limit: int = 10) -> list:
        query = self.db.query(
            GymClass.class_type,
            func.count(GymClass.id).label('class_count'),
            func.sum(GymClass.current_participants).label('total_participants')
        ).filter(GymClass.status != 'cancelled')
        
        if start_date:
            query = query.filter(GymClass.class_date >= start_date)
        
        if end_date:
            query = query.filter(GymClass.class_date <= end_date)
        
        query = query.group_by(GymClass.class_type).order_by(
            func.sum(GymClass.current_participants).desc()
        ).limit(limit)
        
        results = query.all()
        
        popular_classes = []
        for result in results:
            class_type = result.class_type or '未分类'
            type_config = Config.CLASS_TYPES.get(class_type, {})
            type_name = type_config.get('name', class_type)
            
            popular_classes.append({
                'class_type': class_type,
                'class_type_name': type_name,
                'class_count': result.class_count,
                'total_participants': result.total_participants
            })
        
        return popular_classes
    
    def complete_class(self, class_id: int) -> bool:
        gym_class = self.get_class_by_id(class_id)
        
        if not gym_class:
            raise ValueError(f"课程 ID {class_id} 不存在")
        
        if gym_class.status == 'completed':
            raise ValueError(f"课程已标记为完成")
        
        if gym_class.status == 'cancelled':
            raise ValueError(f"课程已取消，无法标记为完成")
        
        gym_class.status = 'completed'
        self.db.commit()
        
        return True
