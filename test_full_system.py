from datetime import datetime, timedelta
from database import init_db, SessionLocal
from services import (
    MemberService, 
    TrainerService, 
    ClassService, 
    EquipmentService,
    AttendanceService,
    ConsumptionService,
    ReminderService
)
from config import Config

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_success(message):
    print(f"  ✓ {message}")

def print_error(message):
    print(f"  ✗ {message}")

def test_full_system():
    print("\n" + "="*70)
    print("  健身房管理系统 - 全面功能测试")
    print("  测试日期: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*70)
    
    init_db()
    db = SessionLocal()
    
    member_service = MemberService(db)
    trainer_service = TrainerService(db)
    class_service = ClassService(db)
    equipment_service = EquipmentService(db)
    attendance_service = AttendanceService(db)
    consumption_service = ConsumptionService(db)
    reminder_service = ReminderService(db)
    
    passed = 0
    failed = 0
    
    try:
        print_section("第一部分: 基础数据创建")
        
        try:
            member1 = member_service.create_member(
                name="张三",
                phone="13900000001",
                email="zhangsan@test.com",
                gender="男"
            )
            print_success(f"创建会员: {member1.name} (ID: {member1.id})")
            passed += 1
        except Exception as e:
            print_error(f"创建会员失败: {e}")
            failed += 1
        
        try:
            member2 = member_service.create_member(
                name="李四",
                phone="13900000002",
                email="lisi@test.com",
                gender="女"
            )
            print_success(f"创建会员: {member2.name} (ID: {member2.id})")
            passed += 1
        except Exception as e:
            print_error(f"创建会员失败: {e}")
            failed += 1
        
        try:
            member3 = member_service.create_member(
                name="王五",
                phone="13900000003",
                email="wangwu@test.com",
                gender="男"
            )
            print_success(f"创建会员: {member3.name} (ID: {member3.id})")
            passed += 1
        except Exception as e:
            print_error(f"创建会员失败: {e}")
            failed += 1
        
        try:
            trainer = trainer_service.create_trainer(
                name="刘教练",
                phone="13800000001",
                level="senior",
                specialty="瑜伽、普拉提、有氧操",
                bio="10年健身教练经验"
            )
            print_success(f"创建教练: {trainer.name} (ID: {trainer.id}, 等级: {trainer.level})")
            passed += 1
        except Exception as e:
            print_error(f"创建教练失败: {e}")
            failed += 1
        
        print_section("第二部分: 团体课程管理测试")
        
        class_date_7days = datetime.now() + timedelta(days=7)
        class_date_30days = datetime.now() + timedelta(days=30)
        
        try:
            class1 = class_service.create_class(
                name="高级瑜伽",
                trainer_id=trainer.id,
                class_type="yoga",
                class_level="advanced",
                description="高级瑜伽课程，适合有经验的学员",
                duration=75,
                max_participants=3,
                price=50.0,
                is_free=False,
                class_date=class_date_30days,
                class_time="18:00",
                location="大瑜伽室",
                waitlist_enabled=True,
                max_waitlist=10
            )
            type_name = Config.CLASS_TYPES.get(class1.class_type, {}).get('name', class1.class_type)
            level_name = Config.CLASS_LEVELS.get(class1.class_level, {}).get('name', class1.class_level)
            print_success(f"创建课程: {class1.name} (类型: {type_name}, 难度: {level_name})")
            print_success(f"  价格: {'免费' if class1.is_free else f'{class1.price}元'}, 等待列表: {'已启用' if class1.waitlist_enabled else '未启用'}")
            passed += 1
        except Exception as e:
            print_error(f"创建课程失败: {e}")
            failed += 1
        
        try:
            class2 = class_service.create_class(
                name="动感单车",
                trainer_id=trainer.id,
                class_type="spinning",
                class_level="intermediate",
                description="高强度有氧训练",
                duration=45,
                max_participants=25,
                price=0.0,
                is_free=True,
                class_date=class_date_7days,
                class_time="19:00",
                location="动感单车室",
                waitlist_enabled=False,
                max_waitlist=0
            )
            type_name = Config.CLASS_TYPES.get(class2.class_type, {}).get('name', class2.class_type)
            level_name = Config.CLASS_LEVELS.get(class2.class_level, {}).get('name', class2.class_level)
            print_success(f"创建课程: {class2.name} (类型: {type_name}, 难度: {level_name})")
            print_success(f"  价格: {'免费' if class2.is_free else f'{class2.price}元'}")
            passed += 1
        except Exception as e:
            print_error(f"创建课程失败: {e}")
            failed += 1
        
        try:
            start_date = datetime.now() + timedelta(days=31)
            end_date = datetime.now() + timedelta(days=60)
            
            batch_classes = class_service.create_batch_classes(
                name="晚间有氧操",
                trainer_id=trainer.id,
                class_type="aerobics",
                class_level="all_levels",
                description="适合所有级别的有氧操课程",
                duration=60,
                max_participants=30,
                start_date=start_date,
                end_date=end_date,
                class_time="19:30",
                days_of_week=[0, 2, 4],
                location="有氧操室",
                waitlist_enabled=True,
                max_waitlist=15
            )
            print_success(f"批量创建课程: 成功创建 {len(batch_classes)} 节课程")
            if batch_classes:
                print_success(f"  第一节: {batch_classes[0].class_date.strftime('%Y-%m-%d')} {batch_classes[0].class_time}")
                print_success(f"  最后一节: {batch_classes[-1].class_date.strftime('%Y-%m-%d')} {batch_classes[-1].class_time}")
            passed += 1
        except Exception as e:
            print_error(f"批量创建课程失败: {e}")
            failed += 1
        
        try:
            booking1 = class_service.book_class(member1.id, class1.id)
            if booking1.is_on_waitlist:
                print_success(f"会员 {member1.name} 预约课程: 已加入等待列表 (位置: {booking1.waitlist_position})")
            else:
                print_success(f"会员 {member1.name} 预约课程: 预约成功")
            passed += 1
        except Exception as e:
            print_error(f"预约课程失败: {e}")
            failed += 1
        
        try:
            booking2 = class_service.book_class(member2.id, class1.id)
            if booking2.is_on_waitlist:
                print_success(f"会员 {member2.name} 预约课程: 已加入等待列表 (位置: {booking2.waitlist_position})")
            else:
                print_success(f"会员 {member2.name} 预约课程: 预约成功")
            passed += 1
        except Exception as e:
            print_error(f"预约课程失败: {e}")
            failed += 1
        
        try:
            booking3 = class_service.book_class(member3.id, class1.id)
            if booking3.is_on_waitlist:
                print_success(f"会员 {member3.name} 预约课程: 已加入等待列表 (位置: {booking3.waitlist_position})")
            else:
                print_success(f"会员 {member3.name} 预约课程: 预约成功")
            passed += 1
        except Exception as e:
            print_error(f"预约课程失败: {e}")
            failed += 1
        
        db.refresh(class1)
        print_success(f"课程 {class1.name} 当前状态: {class1.current_participants}/{class1.max_participants} 人预约, 等待列表: {class1.current_waitlist} 人")
        
        try:
            class_service.cancel_booking(booking2.id, reason="时间冲突")
            print_success(f"取消预约: 会员 {member2.name} 取消了预约")
            passed += 1
            
            db.refresh(class1)
            print_success(f"课程 {class1.name} 取消后状态: {class1.current_participants}/{class1.max_participants} 人, 等待列表: {class1.current_waitlist} 人")
            
            db.refresh(booking3)
            if not booking3.is_on_waitlist:
                print_success(f"等待列表递补: 会员 {member3.name} 已从等待列表移至正式预约")
            passed += 1
        except Exception as e:
            print_error(f"取消预约测试失败: {e}")
            failed += 1
        
        try:
            search_results = class_service.search_classes(
                keyword="瑜伽",
                class_type="yoga",
                is_full=None
            )
            print_success(f"高级搜索: 找到 {len(search_results)} 节瑜伽课程")
            for c in search_results:
                print_success(f"  - {c.name} ({c.class_date.strftime('%Y-%m-%d')} {c.class_time})")
            passed += 1
        except Exception as e:
            print_error(f"高级搜索失败: {e}")
            failed += 1
        
        try:
            attendance_data = {
                member1.id: 'present',
                member3.id: 'present'
            }
            marked_count = class_service.mark_class_attendance(class1.id, attendance_data)
            print_success(f"批量标记考勤: 成功标记 {marked_count} 人")
            passed += 1
        except Exception as e:
            print_error(f"批量标记考勤失败: {e}")
            failed += 1
        
        try:
            stats = class_service.get_class_statistics(class1.id)
            print_success(f"课程统计: 课程 {stats['class_name']}")
            print_success(f"  预约率: {stats['current_participants']}/{stats['max_participants']} 人")
            print_success(f"  出勤率: {stats['attendance_rate']}%")
            print_success(f"  等待列表: {stats['waitlist_count']} 人")
            passed += 1
        except Exception as e:
            print_error(f"获取课程统计失败: {e}")
            failed += 1
        
        try:
            trainer_stats = class_service.get_trainer_class_statistics(trainer.id)
            print_success(f"教练课程统计: {trainer_stats['trainer_name']}")
            print_success(f"  总课程数: {trainer_stats['total_classes']} 节")
            print_success(f"  平均占用率: {trainer_stats['avg_occupancy_rate']}%")
            print_success(f"  平均出勤率: {trainer_stats['attendance_rate']}%")
            passed += 1
        except Exception as e:
            print_error(f"获取教练统计失败: {e}")
            failed += 1
        
        try:
            popular_classes = class_service.get_popular_classes(limit=5)
            print_success(f"热门课程统计: 共 {len(popular_classes)} 种类型")
            for i, cls in enumerate(popular_classes, 1):
                print_success(f"  {i}. {cls['class_type_name']}: {cls['class_count']}节, {cls['total_participants']}人次")
            passed += 1
        except Exception as e:
            print_error(f"获取热门课程失败: {e}")
            failed += 1
        
        try:
            class_service.complete_class(class1.id)
            db.refresh(class1)
            print_success(f"标记课程完成: {class1.name} (状态: {class1.status})")
            passed += 1
        except Exception as e:
            print_error(f"标记课程完成失败: {e}")
            failed += 1
        
        print_section("第三部分: 其他功能测试")
        
        try:
            equipment = equipment_service.create_equipment(
                name="跑步机A1",
                type=" cardio",
                brand="Technogym",
                model="Run 1000",
                purchase_price=25000.0,
                location="有氧区",
                description="高端商用跑步机"
            )
            print_success(f"创建器材: {equipment.name} (品牌: {equipment.brand})")
            passed += 1
        except Exception as e:
            print_error(f"创建器材失败: {e}")
            failed += 1
        
        try:
            repair = equipment_service.report_repair(
                equipment_id=equipment.id,
                description="皮带异响，需要检查",
                severity="minor",
                reported_by="前台",
                estimated_cost=500.0
            )
            print_success(f"报修器材: {equipment.name} (维修ID: {repair.id})")
            passed += 1
            
            db.refresh(equipment)
            print_success(f"  器材状态: {equipment.status}")
            passed += 1
        except Exception as e:
            print_error(f"报修器材失败: {e}")
            failed += 1
        
        try:
            attendance = attendance_service.check_in(
                member_id=member1.id,
                location="前台",
                notes="晚间健身"
            )
            print_success(f"会员签到: {member1.name} (时间: {attendance.check_in_time.strftime('%H:%M:%S')})")
            passed += 1
        except Exception as e:
            print_error(f"签到失败: {e}")
            failed += 1
        
        try:
            attendance = attendance_service.check_out(
                member_id=member1.id,
                notes="完成锻炼"
            )
            print_success(f"会员签退: {member1.name} (停留时长: {attendance.duration}分钟)")
            passed += 1
        except Exception as e:
            print_error(f"签退失败: {e}")
            failed += 1
        
        try:
            consumption = consumption_service.create_consumption(
                member_id=member1.id,
                consumption_type="product",
                description="购买蛋白粉",
                amount=198.0,
                payment_method="wechat"
            )
            print_success(f"创建消费记录: {consumption.description} (金额: {consumption.amount}元)")
            passed += 1
        except Exception as e:
            print_error(f"创建消费记录失败: {e}")
            failed += 1
        
        try:
            reminder = reminder_service.create_reminder(
                member_id=member1.id,
                reminder_type="birthday_reminder",
                reminder_date=datetime.now() + timedelta(days=5),
                description="张三的生日即将到来"
            )
            print_success(f"创建提醒: {reminder.reminder_type} (日期: {reminder.reminder_date.strftime('%Y-%m-%d')})")
            passed += 1
        except Exception as e:
            print_error(f"创建提醒失败: {e}")
            failed += 1
        
        print_section("第四部分: 会员卡功能测试")
        
        try:
            membership = member_service.purchase_membership(
                member_id=member1.id,
                membership_type="monthly",
                start_date=datetime.now()
            )
            config = Config.MEMBERSHIP_TYPES.get('monthly', {})
            print_success(f"购买会员卡: {config.get('name', '月卡')} (有效期: {membership.start_date.strftime('%Y-%m-%d')} 至 {membership.end_date.strftime('%Y-%m-%d')})")
            passed += 1
        except Exception as e:
            print_error(f"购买会员卡失败: {e}")
            failed += 1
        
        try:
            is_valid = member_service.check_membership_validity(member1.id)
            print_success(f"检查会员有效期: {member1.name} 的会员卡 {'有效' if is_valid else '无效'}")
            passed += 1
        except Exception as e:
            print_error(f"检查会员有效期失败: {e}")
            failed += 1
        
        print_section("测试结果汇总")
        print(f"\n  总测试项: {passed + failed}")
        print(f"  通过: {passed} 项")
        print(f"  失败: {failed} 项")
        
        if failed == 0:
            print(f"\n  ✓ 所有测试通过！系统功能正常。")
        else:
            print(f"\n  ✗ 有 {failed} 项测试失败，请检查。")
        
        print("\n" + "="*70)
        
    except Exception as e:
        print(f"\n  测试过程中发生异常: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

if __name__ == "__main__":
    test_full_system()
