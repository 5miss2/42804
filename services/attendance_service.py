from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Attendance, Member

class AttendanceService:
    def __init__(self, db: Session):
        self.db = db
    
    def check_in(self, member_id: int, location: str = None, 
                 notes: str = None) -> Attendance:
        member = self.db.query(Member).filter(Member.id == member_id).first()
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        if member.status != 'active':
            raise ValueError(f"会员 {member.name} 已失效")
        
        existing_check_in = self.db.query(Attendance).filter(
            Attendance.member_id == member_id,
            Attendance.check_out_time == None
        ).first()
        
        if existing_check_in:
            raise ValueError(f"会员 {member.name} 已在打卡中，请先签退")
        
        attendance = Attendance(
            member_id=member_id,
            check_in_time=datetime.now(),
            location=location,
            notes=notes
        )
        
        self.db.add(attendance)
        self.db.commit()
        self.db.refresh(attendance)
        
        return attendance
    
    def check_out(self, member_id: int, notes: str = None) -> Attendance:
        member = self.db.query(Member).filter(Member.id == member_id).first()
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        attendance = self.db.query(Attendance).filter(
            Attendance.member_id == member_id,
            Attendance.check_out_time == None
        ).first()
        
        if not attendance:
            raise ValueError(f"会员 {member.name} 没有进行中的打卡记录")
        
        check_out_time = datetime.now()
        attendance.check_out_time = check_out_time
        
        check_in_time = attendance.check_in_time
        if check_in_time:
            duration_seconds = (check_out_time - check_in_time).total_seconds()
            attendance.duration = int(duration_seconds / 60)
        
        if notes:
            attendance.notes = notes
        
        self.db.commit()
        self.db.refresh(attendance)
        
        return attendance
    
    def get_attendance_by_id(self, attendance_id: int) -> Attendance:
        return self.db.query(Attendance).filter(Attendance.id == attendance_id).first()
    
    def get_member_attendance(self, member_id: int, start_date: datetime = None,
                              end_date: datetime = None) -> list:
        query = self.db.query(Attendance).filter(Attendance.member_id == member_id)
        
        if start_date:
            query = query.filter(Attendance.check_in_time >= start_date)
        
        if end_date:
            query = query.filter(Attendance.check_in_time <= end_date)
        
        return query.order_by(Attendance.check_in_time.desc()).all()
    
    def get_all_attendance(self, start_date: datetime = None,
                           end_date: datetime = None, location: str = None) -> list:
        query = self.db.query(Attendance)
        
        if start_date:
            query = query.filter(Attendance.check_in_time >= start_date)
        
        if end_date:
            query = query.filter(Attendance.check_in_time <= end_date)
        
        if location:
            query = query.filter(Attendance.location == location)
        
        return query.order_by(Attendance.check_in_time.desc()).all()
    
    def get_active_check_ins(self) -> list:
        return self.db.query(Attendance).filter(
            Attendance.check_out_time == None
        ).order_by(Attendance.check_in_time).all()
    
    def update_attendance(self, attendance_id: int, **kwargs) -> Attendance:
        attendance = self.get_attendance_by_id(attendance_id)
        
        if not attendance:
            raise ValueError(f"考勤记录 ID {attendance_id} 不存在")
        
        allowed_fields = ['location', 'notes']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(attendance, key, value)
        
        self.db.commit()
        self.db.refresh(attendance)
        
        return attendance
    
    def get_attendance_statistics(self, member_id: int = None,
                                   start_date: datetime = None,
                                   end_date: datetime = None) -> dict:
        query = self.db.query(Attendance)
        
        if member_id:
            query = query.filter(Attendance.member_id == member_id)
        
        if start_date:
            query = query.filter(Attendance.check_in_time >= start_date)
        
        if end_date:
            query = query.filter(Attendance.check_in_time <= end_date)
        
        attendances = query.all()
        
        total_check_ins = len(attendances)
        completed_check_ins = len([a for a in attendances if a.check_out_time])
        active_check_ins = total_check_ins - completed_check_ins
        
        total_duration = sum([a.duration or 0 for a in attendances if a.duration])
        
        return {
            'total_check_ins': total_check_ins,
            'completed_check_ins': completed_check_ins,
            'active_check_ins': active_check_ins,
            'total_duration_minutes': total_duration,
            'average_duration_minutes': total_duration / completed_check_ins if completed_check_ins > 0 else 0
        }
