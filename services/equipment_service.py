from datetime import datetime
from sqlalchemy.orm import Session
from models import Equipment, EquipmentRepair

class EquipmentService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_equipment(self, name: str, type: str = None, brand: str = None,
                         model: str = None, purchase_date: datetime = None,
                         purchase_price: float = None, location: str = None,
                         description: str = None) -> Equipment:
        equipment = Equipment(
            name=name,
            type=type,
            brand=brand,
            model=model,
            purchase_date=purchase_date,
            purchase_price=purchase_price,
            location=location,
            description=description,
            status='available'
        )
        
        self.db.add(equipment)
        self.db.commit()
        self.db.refresh(equipment)
        
        return equipment
    
    def get_equipment_by_id(self, equipment_id: int) -> Equipment:
        return self.db.query(Equipment).filter(Equipment.id == equipment_id).first()
    
    def get_all_equipment(self, status: str = None, type: str = None) -> list:
        query = self.db.query(Equipment)
        
        if status:
            query = query.filter(Equipment.status == status)
        
        if type:
            query = query.filter(Equipment.type == type)
        
        return query.all()
    
    def update_equipment(self, equipment_id: int, **kwargs) -> Equipment:
        equipment = self.get_equipment_by_id(equipment_id)
        
        if not equipment:
            raise ValueError(f"器材 ID {equipment_id} 不存在")
        
        allowed_fields = ['name', 'type', 'brand', 'model', 'purchase_date',
                         'purchase_price', 'location', 'description', 'status']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(equipment, key, value)
        
        self.db.commit()
        self.db.refresh(equipment)
        
        return equipment
    
    def delete_equipment(self, equipment_id: int) -> bool:
        equipment = self.get_equipment_by_id(equipment_id)
        
        if not equipment:
            raise ValueError(f"器材 ID {equipment_id} 不存在")
        
        pending_repairs = self.db.query(EquipmentRepair).filter(
            EquipmentRepair.equipment_id == equipment_id,
            EquipmentRepair.status.in_(['reported', 'in_progress'])
        ).all()
        
        if pending_repairs:
            raise ValueError(f"器材 {equipment.name} 有待处理的维修记录，无法删除")
        
        equipment.status = 'out_of_service'
        self.db.commit()
        
        return True
    
    def report_repair(self, equipment_id: int, description: str,
                      severity: str = 'minor', reported_by: str = None,
                      estimated_cost: float = None) -> EquipmentRepair:
        equipment = self.get_equipment_by_id(equipment_id)
        
        if not equipment:
            raise ValueError(f"器材 ID {equipment_id} 不存在")
        
        if severity not in ['minor', 'moderate', 'major', 'critical']:
            raise ValueError(f"严重程度无效，只能是 'minor', 'moderate', 'major', 'critical'")
        
        repair = EquipmentRepair(
            equipment_id=equipment_id,
            description=description,
            severity=severity,
            reported_by=reported_by,
            status='reported',
            estimated_cost=estimated_cost
        )
        
        equipment.status = 'under_repair'
        
        self.db.add(repair)
        self.db.commit()
        self.db.refresh(repair)
        
        return repair
    
    def get_repair_by_id(self, repair_id: int) -> EquipmentRepair:
        return self.db.query(EquipmentRepair).filter(EquipmentRepair.id == repair_id).first()
    
    def get_all_repairs(self, status: str = None, equipment_id: int = None) -> list:
        query = self.db.query(EquipmentRepair)
        
        if status:
            query = query.filter(EquipmentRepair.status == status)
        
        if equipment_id:
            query = query.filter(EquipmentRepair.equipment_id == equipment_id)
        
        return query.order_by(EquipmentRepair.report_date.desc()).all()
    
    def start_repair(self, repair_id: int, start_date: datetime = None,
                     actual_cost: float = None, notes: str = None) -> EquipmentRepair:
        repair = self.get_repair_by_id(repair_id)
        
        if not repair:
            raise ValueError(f"维修记录 ID {repair_id} 不存在")
        
        if repair.status != 'reported':
            raise ValueError(f"维修记录状态不是 'reported'，当前状态: {repair.status}")
        
        if start_date is None:
            start_date = datetime.now()
        
        repair.status = 'in_progress'
        repair.start_date = start_date
        repair.actual_cost = actual_cost
        repair.notes = notes
        
        self.db.commit()
        self.db.refresh(repair)
        
        return repair
    
    def complete_repair(self, repair_id: int, completion_date: datetime = None,
                        actual_cost: float = None, notes: str = None) -> EquipmentRepair:
        repair = self.get_repair_by_id(repair_id)
        
        if not repair:
            raise ValueError(f"维修记录 ID {repair_id} 不存在")
        
        if repair.status not in ['reported', 'in_progress']:
            raise ValueError(f"维修记录状态无效，当前状态: {repair.status}")
        
        if completion_date is None:
            completion_date = datetime.now()
        
        repair.status = 'completed'
        repair.completion_date = completion_date
        if actual_cost:
            repair.actual_cost = actual_cost
        if notes:
            repair.notes = notes
        
        equipment = repair.equipment
        if equipment:
            equipment.status = 'available'
        
        self.db.commit()
        self.db.refresh(repair)
        
        return repair
    
    def cancel_repair(self, repair_id: int, notes: str = None) -> EquipmentRepair:
        repair = self.get_repair_by_id(repair_id)
        
        if not repair:
            raise ValueError(f"维修记录 ID {repair_id} 不存在")
        
        if repair.status == 'completed':
            raise ValueError(f"维修记录已完成，无法取消")
        
        repair.status = 'cancelled'
        if notes:
            repair.notes = notes
        
        equipment = repair.equipment
        if equipment:
            equipment.status = 'available'
        
        self.db.commit()
        self.db.refresh(repair)
        
        return repair
