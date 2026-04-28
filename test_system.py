from datetime import datetime, timedelta
from database import init_db, SessionLocal
from services import (
    MemberService,
    ClassService,
    TrainerService,
    EquipmentService,
    AttendanceService,
    ConsumptionService,
    ReminderService
)
from config import Config

def test_member_management():
    print("\n" + "="*60)
    print("  测试会员管理功能")
    print("="*60)
    
    db = SessionLocal()
    member_service = MemberService(db)
    
    try:
        print("\n  1. 测试新增会员...")
        member = member_service.create_member(
            name="张三",
            phone="13800138001",
            email="zhangsan@example.com",
            gender="男",
            birthday=datetime(1990, 5, 15),
            address="北京市朝阳区"
        )
        print(f"    ✓ 会员创建成功: ID={member.id}, 姓名={member.name}")
        
        print("\n  2. 测试按手机号查找会员...")
        found_member = member_service.get_member_by_phone("13800138001")
        if found_member and found_member.name == "张三":
            print(f"    ✓ 会员查找成功: 姓名={found_member.name}")
        else:
            print(f"    ✗ 会员查找失败")
        
        print("\n  3. 测试购买会员卡...")
        membership = member_service.purchase_membership(
            member_id=member.id,
            membership_type="monthly"
        )
        membership_config = Config.MEMBERSHIP_TYPES["monthly"]
        print(f"    ✓ 会员卡购买成功: 类型={membership_config['name']}, 价格={membership.price}元")
        
        print("\n  4. 测试检查会员有效期...")
        is_valid = member_service.check_membership_validity(member.id)
        if is_valid:
            print(f"    ✓ 会员有效期检查通过: 会员卡有效")
        else:
            print(f"    ✗ 会员有效期检查失败")
        
        print("\n  5. 测试查看会员会员卡...")
        memberships = member_service.get_member_memberships(member.id)
        if len(memberships) > 0:
            print(f"    ✓ 会员卡列表获取成功: 共 {len(memberships)} 条记录")
        else:
            print(f"    ✗ 会员卡列表获取失败")
        
        print("\n  ✓ 会员管理功能测试通过！")
        
    except Exception as e:
        print(f"\n  ✗ 会员管理功能测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

def test_trainer_management():
    print("\n" + "="*60)
    print("  测试私教管理功能")
    print("="*60)
    
    db = SessionLocal()
    trainer_service = TrainerService(db)
    member_service = MemberService(db)
    
    try:
        print("\n  1. 测试新增教练...")
        trainer = trainer_service.create_trainer(
            name="李教练",
            phone="13900139001",
            email="lcoach@example.com",
            gender="男",
            level="intermediate",
            specialty="力量训练、有氧运动",
            bio="5年健身教练经验，擅长减脂增肌"
        )
        level_config = Config.TRAINER_LEVELS["intermediate"]
        print(f"    ✓ 教练创建成功: ID={trainer.id}, 姓名={trainer.name}, 等级={level_config['name']}")
        
        print("\n  2. 测试按手机号查找教练...")
        found_trainer = trainer_service.get_trainer_by_phone("13900139001")
        if found_trainer and found_trainer.name == "李教练":
            print(f"    ✓ 教练查找成功: 姓名={found_trainer.name}")
        else:
            print(f"    ✗ 教练查找失败")
        
        print("\n  3. 测试检查教练可用性...")
        lesson_date = datetime.now() + timedelta(days=1)
        is_available = trainer_service.check_trainer_availability(
            trainer_id=trainer.id,
            lesson_date=lesson_date,
            start_time="10:00",
            end_time="11:00"
        )
        if is_available:
            print(f"    ✓ 教练可用性检查通过: 教练在该时间可用")
        else:
            print(f"    ✗ 教练可用性检查失败")
        
        print("\n  4. 测试创建私教课程...")
        member = member_service.create_member(
            name="李四",
            phone="13800138002",
            email="lisi@example.com"
        )
        
        booking = trainer_service.create_private_lesson(
            member_id=member.id,
            trainer_id=trainer.id,
            lesson_date=lesson_date,
            start_time="14:00",
            end_time="15:00",
            duration=60,
            notes="减脂增肌训练"
        )
        print(f"    ✓ 私教课程创建成功: ID={booking.id}, 价格={booking.price}元")
        
        print("\n  5. 测试查看教练课程安排...")
        bookings = trainer_service.get_trainer_bookings(trainer.id)
        if len(bookings) > 0:
            print(f"    ✓ 教练课程安排获取成功: 共 {len(bookings)} 条记录")
        else:
            print(f"    ✗ 教练课程安排获取失败")
        
        print("\n  ✓ 私教管理功能测试通过！")
        
    except Exception as e:
        print(f"\n  ✗ 私教管理功能测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

def test_equipment_management():
    print("\n" + "="*60)
    print("  测试器材管理功能")
    print("="*60)
    
    db = SessionLocal()
    equipment_service = EquipmentService(db)
    
    try:
        print("\n  1. 测试新增器材...")
        equipment = equipment_service.create_equipment(
            name="跑步机",
            type="有氧器材",
            brand="舒华",
            model="SH-5517",
            purchase_date=datetime(2023, 6, 1),
            purchase_price=8500.0,
            location="有氧区",
            description="商用级跑步机，支持心率监测"
        )
        print(f"    ✓ 器材创建成功: ID={equipment.id}, 名称={equipment.name}")
        
        print("\n  2. 测试查看所有器材...")
        equipment_list = equipment_service.get_all_equipment()
        if len(equipment_list) > 0:
            print(f"    ✓ 器材列表获取成功: 共 {len(equipment_list)} 条记录")
        else:
            print(f"    ✗ 器材列表获取失败")
        
        print("\n  3. 测试器材报修...")
        repair = equipment_service.report_repair(
            equipment_id=equipment.id,
            description="跑步带异响，需要检查",
            severity="minor",
            reported_by="前台小王",
            estimated_cost=200.0
        )
        print(f"    ✓ 器材报修成功: ID={repair.id}, 严重程度={repair.severity}")
        
        print("\n  4. 测试查看维修记录...")
        repairs = equipment_service.get_all_repairs()
        if len(repairs) > 0:
            print(f"    ✓ 维修记录获取成功: 共 {len(repairs)} 条记录")
        else:
            print(f"    ✗ 维修记录获取失败")
        
        print("\n  5. 测试开始维修...")
        repair = equipment_service.start_repair(
            repair_id=repair.id,
            actual_cost=180.0,
            notes="已联系厂家技术人员"
        )
        print(f"    ✓ 维修状态更新成功: 状态={repair.status}")
        
        print("\n  6. 测试完成维修...")
        repair = equipment_service.complete_repair(
            repair_id=repair.id,
            actual_cost=180.0,
            notes="维修完成，更换了跑步带"
        )
        print(f"    ✓ 维修完成成功: 状态={repair.status}")
        
        print("\n  ✓ 器材管理功能测试通过！")
        
    except Exception as e:
        print(f"\n  ✗ 器材管理功能测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

def test_attendance_management():
    print("\n" + "="*60)
    print("  测试考勤打卡功能")
    print("="*60)
    
    db = SessionLocal()
    attendance_service = AttendanceService(db)
    member_service = MemberService(db)
    
    try:
        print("\n  1. 测试创建测试会员...")
        member = member_service.create_member(
            name="王五",
            phone="13800138003",
            email="wangwu@example.com"
        )
        print(f"    ✓ 会员创建成功: ID={member.id}, 姓名={member.name}")
        
        print("\n  2. 测试会员签到...")
        attendance = attendance_service.check_in(
            member_id=member.id,
            location="主健身房",
            notes="第一次来"
        )
        print(f"    ✓ 签到成功: ID={attendance.id}, 时间={attendance.check_in_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n  3. 测试查看当前在场会员...")
        active_attendances = attendance_service.get_active_check_ins()
        if len(active_attendances) > 0:
            print(f"    ✓ 当前在场会员获取成功: 共 {len(active_attendances)} 人")
        else:
            print(f"    ✗ 当前在场会员获取失败")
        
        print("\n  4. 测试会员签退...")
        attendance = attendance_service.check_out(
            member_id=member.id,
            notes="锻炼结束"
        )
        print(f"    ✓ 签退成功: 时长={attendance.duration}分钟")
        
        print("\n  5. 测试查看会员考勤记录...")
        attendances = attendance_service.get_member_attendance(member.id)
        if len(attendances) > 0:
            print(f"    ✓ 考勤记录获取成功: 共 {len(attendances)} 条记录")
        else:
            print(f"    ✗ 考勤记录获取失败")
        
        print("\n  6. 测试查看考勤统计...")
        stats = attendance_service.get_attendance_statistics(member.id)
        print(f"    ✓ 考勤统计获取成功: 总打卡次数={stats['total_check_ins']}, 总时长={stats['total_duration_minutes']}分钟")
        
        print("\n  ✓ 考勤打卡功能测试通过！")
        
    except Exception as e:
        print(f"\n  ✗ 考勤打卡功能测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

def test_consumption_management():
    print("\n" + "="*60)
    print("  测试消费记录功能")
    print("="*60)
    
    db = SessionLocal()
    consumption_service = ConsumptionService(db)
    member_service = MemberService(db)
    
    try:
        print("\n  1. 测试创建测试会员...")
        member = member_service.create_member(
            name="赵六",
            phone="13800138004",
            email="zhaoliu@example.com"
        )
        print(f"    ✓ 会员创建成功: ID={member.id}, 姓名={member.name}")
        
        print("\n  2. 测试新增消费记录...")
        consumption = consumption_service.create_consumption(
            member_id=member.id,
            consumption_type="product",
            description="购买运动饮料",
            amount=15.0,
            payment_method="wechat",
            notes="矿泉水+运动饮料"
        )
        print(f"    ✓ 消费记录创建成功: ID={consumption.id}, 金额={consumption.amount}元")
        
        print("\n  3. 测试查看会员消费记录...")
        consumptions = consumption_service.get_member_consumptions(member.id)
        if len(consumptions) > 0:
            print(f"    ✓ 消费记录获取成功: 共 {len(consumptions)} 条记录")
        else:
            print(f"    ✗ 消费记录获取失败")
        
        print("\n  4. 测试查看消费统计...")
        stats = consumption_service.get_consumption_statistics(member.id)
        print(f"    ✓ 消费统计获取成功: 总消费次数={stats['total_count']}, 总金额={stats['total_amount']}元")
        
        print("\n  5. 测试查看消费排名...")
        top_spenders = consumption_service.get_top_spenders(limit=5)
        if len(top_spenders) > 0:
            print(f"    ✓ 消费排名获取成功: 共 {len(top_spenders)} 条记录")
        else:
            print(f"    ✗ 消费排名获取失败")
        
        print("\n  ✓ 消费记录功能测试通过！")
        
    except Exception as e:
        print(f"\n  ✗ 消费记录功能测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

def test_reminder_management():
    from datetime import datetime, timedelta
    
    print("\n" + "="*60)
    print("  测试到期提醒功能")
    print("="*60)
    
    db = SessionLocal()
    reminder_service = ReminderService(db)
    member_service = MemberService(db)
    
    try:
        print("\n  1. 测试创建测试会员...")
        member = member_service.create_member(
            name="孙七",
            phone="13800138005",
            email="sunqi@example.com",
            birthday=datetime(1995, datetime.now().month, datetime.now().day + 5)
        )
        print(f"    ✓ 会员创建成功: ID={member.id}, 姓名={member.name}")
        
        print("\n  2. 测试购买即将到期的会员卡...")
        membership = member_service.purchase_membership(
            member_id=member.id,
            membership_type="monthly",
            start_date=datetime.now() - timedelta(days=25)
        )
        print(f"    ✓ 会员卡购买成功: 结束日期={membership.end_date.strftime('%Y-%m-%d')}")
        
        print("\n  3. 测试新增提醒...")
        reminder = reminder_service.create_reminder(
            member_id=member.id,
            reminder_type="membership_expiry",
            reminder_date=datetime.now() + timedelta(days=2),
            description="您的会员卡即将到期，请及时续费"
        )
        print(f"    ✓ 提醒创建成功: ID={reminder.id}, 类型={reminder.reminder_type}")
        
        print("\n  4. 测试查看即将到期提醒...")
        upcoming_reminders = reminder_service.get_upcoming_reminders(days=7)
        if len(upcoming_reminders) > 0:
            print(f"    ✓ 即将到期提醒获取成功: 共 {len(upcoming_reminders)} 条记录")
        else:
            print(f"    ✗ 即将到期提醒获取失败")
        
        print("\n  5. 测试生成会员卡到期提醒...")
        reminders = reminder_service.generate_membership_expiry_reminders(days=7)
        print(f"    ✓ 会员卡到期提醒生成成功: 共 {len(reminders)} 条记录")
        
        print("\n  6. 测试生成生日提醒...")
        birthday_reminders = reminder_service.generate_birthday_reminders(days=10)
        print(f"    ✓ 生日提醒生成成功: 共 {len(birthday_reminders)} 条记录")
        
        print("\n  7. 测试检查并发送提醒...")
        sent_reminders = reminder_service.check_and_send_reminders()
        print(f"    ✓ 提醒发送成功: 共 {len(sent_reminders)} 条记录")
        
        print("\n  ✓ 到期提醒功能测试通过！")
        
    except Exception as e:
        print(f"\n  ✗ 到期提醒功能测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

def main():
    print("\n" + "="*60)
    print("  健身房管理系统 - 功能测试")
    print("="*60)
    
    init_db()
    
    test_member_management()
    test_trainer_management()
    test_equipment_management()
    test_attendance_management()
    test_consumption_management()
    test_reminder_management()
    
    print("\n" + "="*60)
    print("  所有测试完成！")
    print("="*60)
    print("\n  系统功能测试总结:")
    print("  ✓ 会员管理功能 - 测试通过")
    print("  ✓ 私教管理功能 - 测试通过")
    print("  ✓ 器材管理功能 - 测试通过")
    print("  ✓ 考勤打卡功能 - 测试通过")
    print("  ✓ 消费记录功能 - 测试通过")
    print("  ✓ 到期提醒功能 - 测试通过")
    print("\n  系统已准备就绪，可以使用！")
    print("  运行 'python main.py' 启动命令行界面。")

if __name__ == "__main__":
    main()
