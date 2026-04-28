from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Reminder, Member, Membership
from config import Config

class ReminderService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_reminder(self, member_id: int, reminder_type: str,
                        reminder_date: datetime, description: str = None) -> Reminder:
        member = self.db.query(Member).filter(Member.id == member_id).first()
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        valid_types = [
            'membership_expiry', 'class_reminder', 
            'private_lesson_reminder', 'birthday_reminder', 'other'
        ]
        
        if reminder_type not in valid_types:
            raise ValueError(f"提醒类型无效，必须是以下之一: {', '.join(valid_types)}")
        
        if reminder_date < datetime.now():
            raise ValueError("提醒日期不能早于当前时间")
        
        reminder = Reminder(
            member_id=member_id,
            reminder_type=reminder_type,
            reminder_date=reminder_date,
            description=description,
            status='pending'
        )
        
        self.db.add(reminder)
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def get_reminder_by_id(self, reminder_id: int) -> Reminder:
        return self.db.query(Reminder).filter(Reminder.id == reminder_id).first()
    
    def get_member_reminders(self, member_id: int, status: str = None,
                              reminder_type: str = None) -> list:
        query = self.db.query(Reminder).filter(Reminder.member_id == member_id)
        
        if status:
            query = query.filter(Reminder.status == status)
        
        if reminder_type:
            query = query.filter(Reminder.reminder_type == reminder_type)
        
        return query.order_by(Reminder.reminder_date).all()
    
    def get_upcoming_reminders(self, days: int = 7) -> list:
        from datetime import datetime, timedelta
        
        today = datetime.now()
        end_date = today + timedelta(days=days)
        
        return self.db.query(Reminder).filter(
            Reminder.status == 'pending',
            Reminder.reminder_date <= end_date,
            Reminder.reminder_date >= today
        ).order_by(Reminder.reminder_date).all()
    
    def get_all_reminders(self, status: str = None, reminder_type: str = None,
                          start_date: datetime = None, end_date: datetime = None) -> list:
        query = self.db.query(Reminder)
        
        if status:
            query = query.filter(Reminder.status == status)
        
        if reminder_type:
            query = query.filter(Reminder.reminder_type == reminder_type)
        
        if start_date:
            query = query.filter(Reminder.reminder_date >= start_date)
        
        if end_date:
            query = query.filter(Reminder.reminder_date <= end_date)
        
        return query.order_by(Reminder.reminder_date.desc()).all()
    
    def update_reminder(self, reminder_id: int, **kwargs) -> Reminder:
        reminder = self.get_reminder_by_id(reminder_id)
        
        if not reminder:
            raise ValueError(f"提醒 ID {reminder_id} 不存在")
        
        allowed_fields = ['reminder_type', 'reminder_date', 'description', 'status']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                if key == 'reminder_date' and value < datetime.now():
                    raise ValueError("提醒日期不能早于当前时间")
                setattr(reminder, key, value)
        
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def mark_as_sent(self, reminder_id: int) -> Reminder:
        reminder = self.get_reminder_by_id(reminder_id)
        
        if not reminder:
            raise ValueError(f"提醒 ID {reminder_id} 不存在")
        
        reminder.status = 'sent'
        reminder.sent_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def cancel_reminder(self, reminder_id: int) -> Reminder:
        reminder = self.get_reminder_by_id(reminder_id)
        
        if not reminder:
            raise ValueError(f"提醒 ID {reminder_id} 不存在")
        
        if reminder.status == 'sent':
            raise ValueError(f"提醒已发送，无法取消")
        
        reminder.status = 'cancelled'
        
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def generate_membership_expiry_reminders(self, days: int = 7) -> list:
        from datetime import datetime, timedelta
        
        today = datetime.now()
        expiry_date = today + timedelta(days=days)
        
        expiring_memberships = self.db.query(Membership).filter(
            Membership.status == 'active',
            Membership.end_date <= expiry_date,
            Membership.end_date >= today
        ).all()
        
        created_reminders = []
        
        for membership in expiring_memberships:
            existing_reminder = self.db.query(Reminder).filter(
                Reminder.member_id == membership.member_id,
                Reminder.reminder_type == 'membership_expiry',
                Reminder.status == 'pending'
            ).first()
            
            if not existing_reminder:
                membership_config = Config.MEMBERSHIP_TYPES.get(membership.membership_type, {})
                membership_name = membership_config.get('name', membership.membership_type)
                
                reminder = Reminder(
                    member_id=membership.member_id,
                    reminder_type='membership_expiry',
                    reminder_date=membership.end_date - timedelta(days=days),
                    description=f"您的{membership_name}将于 {membership.end_date.strftime('%Y-%m-%d')} 到期，请及时续费。",
                    status='pending'
                )
                
                self.db.add(reminder)
                created_reminders.append(reminder)
        
        self.db.commit()
        
        for reminder in created_reminders:
            self.db.refresh(reminder)
        
        return created_reminders
    
    def generate_birthday_reminders(self, days: int = 7) -> list:
        from datetime import datetime, timedelta
        
        today = datetime.now()
        end_date = today + timedelta(days=days)
        
        members = self.db.query(Member).filter(
            Member.status == 'active',
            Member.birthday != None
        ).all()
        
        created_reminders = []
        
        for member in members:
            if member.birthday:
                birthday_this_year = member.birthday.replace(year=today.year)
                
                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                
                if today <= birthday_this_year <= end_date:
                    existing_reminder = self.db.query(Reminder).filter(
                        Reminder.member_id == member.id,
                        Reminder.reminder_type == 'birthday_reminder',
                        Reminder.status == 'pending'
                    ).first()
                    
                    if not existing_reminder:
                        reminder = Reminder(
                            member_id=member.id,
                            reminder_type='birthday_reminder',
                            reminder_date=birthday_this_year - timedelta(days=3),
                            description=f"会员 {member.name} 的生日将于 {birthday_this_year.strftime('%Y-%m-%d')} 到来，请注意准备生日祝福。",
                            status='pending'
                        )
                        
                        self.db.add(reminder)
                        created_reminders.append(reminder)
        
        self.db.commit()
        
        for reminder in created_reminders:
            self.db.refresh(reminder)
        
        return created_reminders
    
    def check_and_send_reminders(self) -> list:
        from datetime import datetime
        
        now = datetime.now()
        
        pending_reminders = self.db.query(Reminder).filter(
            Reminder.status == 'pending',
            Reminder.reminder_date <= now
        ).all()
        
        sent_reminders = []
        
        for reminder in pending_reminders:
            reminder.status = 'sent'
            reminder.sent_at = now
            sent_reminders.append(reminder)
        
        self.db.commit()
        
        return sent_reminders
