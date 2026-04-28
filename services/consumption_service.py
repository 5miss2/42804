from datetime import datetime
from sqlalchemy.orm import Session
from models import ConsumptionRecord, Member

class ConsumptionService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_consumption(self, member_id: int, consumption_type: str,
                           description: str, amount: float,
                           payment_method: str = None, related_id: int = None,
                           related_type: str = None, notes: str = None) -> ConsumptionRecord:
        member = self.db.query(Member).filter(Member.id == member_id).first()
        
        if not member:
            raise ValueError(f"会员 ID {member_id} 不存在")
        
        if amount < 0:
            raise ValueError("消费金额不能为负数")
        
        valid_types = [
            'membership', 'private_lesson', 'class_booking', 
            'product', 'service', 'other'
        ]
        
        if consumption_type not in valid_types:
            raise ValueError(f"消费类型无效，必须是以下之一: {', '.join(valid_types)}")
        
        consumption = ConsumptionRecord(
            member_id=member_id,
            consumption_type=consumption_type,
            description=description,
            amount=amount,
            payment_method=payment_method,
            related_id=related_id,
            related_type=related_type,
            notes=notes
        )
        
        self.db.add(consumption)
        self.db.commit()
        self.db.refresh(consumption)
        
        return consumption
    
    def get_consumption_by_id(self, consumption_id: int) -> ConsumptionRecord:
        return self.db.query(ConsumptionRecord).filter(
            ConsumptionRecord.id == consumption_id
        ).first()
    
    def get_member_consumptions(self, member_id: int, consumption_type: str = None,
                                 start_date: datetime = None, end_date: datetime = None) -> list:
        query = self.db.query(ConsumptionRecord).filter(
            ConsumptionRecord.member_id == member_id
        )
        
        if consumption_type:
            query = query.filter(ConsumptionRecord.consumption_type == consumption_type)
        
        if start_date:
            query = query.filter(ConsumptionRecord.transaction_date >= start_date)
        
        if end_date:
            query = query.filter(ConsumptionRecord.transaction_date <= end_date)
        
        return query.order_by(ConsumptionRecord.transaction_date.desc()).all()
    
    def get_all_consumptions(self, consumption_type: str = None,
                              start_date: datetime = None, end_date: datetime = None,
                              payment_method: str = None) -> list:
        query = self.db.query(ConsumptionRecord)
        
        if consumption_type:
            query = query.filter(ConsumptionRecord.consumption_type == consumption_type)
        
        if start_date:
            query = query.filter(ConsumptionRecord.transaction_date >= start_date)
        
        if end_date:
            query = query.filter(ConsumptionRecord.transaction_date <= end_date)
        
        if payment_method:
            query = query.filter(ConsumptionRecord.payment_method == payment_method)
        
        return query.order_by(ConsumptionRecord.transaction_date.desc()).all()
    
    def update_consumption(self, consumption_id: int, **kwargs) -> ConsumptionRecord:
        consumption = self.get_consumption_by_id(consumption_id)
        
        if not consumption:
            raise ValueError(f"消费记录 ID {consumption_id} 不存在")
        
        allowed_fields = ['description', 'payment_method', 'notes']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(consumption, key, value)
        
        self.db.commit()
        self.db.refresh(consumption)
        
        return consumption
    
    def delete_consumption(self, consumption_id: int) -> bool:
        consumption = self.get_consumption_by_id(consumption_id)
        
        if not consumption:
            raise ValueError(f"消费记录 ID {consumption_id} 不存在")
        
        self.db.delete(consumption)
        self.db.commit()
        
        return True
    
    def get_consumption_statistics(self, member_id: int = None,
                                    consumption_type: str = None,
                                    start_date: datetime = None,
                                    end_date: datetime = None) -> dict:
        query = self.db.query(ConsumptionRecord)
        
        if member_id:
            query = query.filter(ConsumptionRecord.member_id == member_id)
        
        if consumption_type:
            query = query.filter(ConsumptionRecord.consumption_type == consumption_type)
        
        if start_date:
            query = query.filter(ConsumptionRecord.transaction_date >= start_date)
        
        if end_date:
            query = query.filter(ConsumptionRecord.transaction_date <= end_date)
        
        consumptions = query.all()
        
        total_count = len(consumptions)
        total_amount = sum([c.amount for c in consumptions])
        
        type_summary = {}
        for consumption in consumptions:
            c_type = consumption.consumption_type
            if c_type not in type_summary:
                type_summary[c_type] = {
                    'count': 0,
                    'total_amount': 0
                }
            type_summary[c_type]['count'] += 1
            type_summary[c_type]['total_amount'] += consumption.amount
        
        return {
            'total_count': total_count,
            'total_amount': total_amount,
            'average_amount': total_amount / total_count if total_count > 0 else 0,
            'type_summary': type_summary
        }
    
    def get_top_spenders(self, limit: int = 10, start_date: datetime = None,
                         end_date: datetime = None) -> list:
        from sqlalchemy import func
        
        query = self.db.query(
            ConsumptionRecord.member_id,
            func.sum(ConsumptionRecord.amount).label('total_spent'),
            func.count(ConsumptionRecord.id).label('purchase_count')
        )
        
        if start_date:
            query = query.filter(ConsumptionRecord.transaction_date >= start_date)
        
        if end_date:
            query = query.filter(ConsumptionRecord.transaction_date <= end_date)
        
        query = query.group_by(ConsumptionRecord.member_id).order_by(
            func.sum(ConsumptionRecord.amount).desc()
        ).limit(limit)
        
        results = query.all()
        
        top_spenders = []
        for result in results:
            member = self.db.query(Member).filter(Member.id == result.member_id).first()
            top_spenders.append({
                'member': member,
                'total_spent': result.total_spent,
                'purchase_count': result.purchase_count
            })
        
        return top_spenders
