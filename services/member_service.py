from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import Member, Membership, ConsumptionRecord
from config import Config

class MemberService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_member(self, name: str, phone: str, email: str = None, 
                      gender: str = None, birthday: datetime = None, 
                      address: str = None) -> Member:
        try:
            existing_member = self.db.query(Member).filter(
                Member.phone == phone
            ).first()
            
            if existing_member:
                raise ValueError(f"手机号 {phone} 已被注册")
            
            member = Member(
                name=name,
                phone=phone,
                email=email,
                gender=gender,
                birthday=birthday,
                address=address,
                status='active'
            )
            
            self.db.add(member)
            self.db.commit()
            self.db.refresh(member)
            
            return member
        
        except IntegrityError:
            self.db.rollback()
            raise ValueError(f"创建会员失败，可能是手机号已存在")
        
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_member_by_id(self, member_id: int) -> Member:
        return self.db.query(Member).filter(Member.id == member_id).first()
    
    def get_member_by_phone(self, phone: str) -> Member:
        return self.db.query(Member).filter(Member.phone == phone).first()
    
    def get_all_members(self, status: str = None) -> list:
        query = self.db.query(Member)
        
        if status:
            query = query.filter(Member.status == status)
        
        return query.all()
    
    def update_member(self, member_id: int, **kwargs) -> Member:
        member = self.get_member_by_id(member_id)
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        allowed_fields = ['name', 'email', 'gender', 'birthday', 'address', 'status']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(member, key, value)
        
        self.db.commit()
        self.db.refresh(member)
        
        return member
    
    def delete_member(self, member_id: int) -> bool:
        member = self.get_member_by_id(member_id)
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        member.status = 'inactive'
        self.db.commit()
        
        return True
    
    def purchase_membership(self, member_id: int, membership_type: str, 
                            start_date: datetime = None) -> Membership:
        member = self.get_member_by_id(member_id)
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        if membership_type not in Config.MEMBERSHIP_TYPES:
            raise ValueError(f"会员卡类型 {membership_type} 不存在")
        
        membership_config = Config.MEMBERSHIP_TYPES[membership_type]
        
        if start_date is None:
            start_date = datetime.now()
        
        end_date = start_date + timedelta(days=membership_config['duration_days'])
        
        membership = Membership(
            member_id=member_id,
            membership_type=membership_type,
            start_date=start_date,
            end_date=end_date,
            price=membership_config['price'],
            status='active'
        )
        
        self.db.add(membership)
        
        consumption = ConsumptionRecord(
            member_id=member_id,
            consumption_type='membership',
            description=f"购买{membership_config['name']}",
            amount=membership_config['price'],
            related_type='membership'
        )
        
        self.db.add(consumption)
        self.db.commit()
        self.db.refresh(membership)
        
        return membership
    
    def get_member_memberships(self, member_id: int, status: str = None) -> list:
        query = self.db.query(Membership).filter(Membership.member_id == member_id)
        
        if status:
            query = query.filter(Membership.status == status)
        
        return query.order_by(Membership.start_date.desc()).all()
    
    def check_membership_validity(self, member_id: int) -> bool:
        memberships = self.get_member_memberships(member_id, status='active')
        
        for membership in memberships:
            if membership.end_date > datetime.now():
                return True
        
        return False
    
    def get_expiring_memberships(self, days: int = 7) -> list:
        from datetime import datetime, timedelta
        
        today = datetime.now()
        expiry_date = today + timedelta(days=days)
        
        return self.db.query(Membership).filter(
            Membership.status == 'active',
            Membership.end_date <= expiry_date,
            Membership.end_date >= today
        ).all()
