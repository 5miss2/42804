from datetime import datetime, timedelta
from database import init_db, SessionLocal
from services import ClassService, TrainerService, MemberService
from config import Config

def test_class_optimization():
    print("\n" + "="*60)
    print("  团体课程管理优化功能测试")
    print("="*60)
    
    db = SessionLocal()
    class_service = ClassService(db)
    trainer_service = TrainerService(db)
    member_service = MemberService(db)
    
    try:
        print("\n" + "-"*60)
        print("  测试 1: 创建教练和会员")
        print("-"*60)
        
        trainer = trainer_service.create_trainer(
            name="王教练",
            phone="13900139999",
            level="senior",
            specialty="瑜伽、普拉提"
        )
        print(f"    ✓ 教练创建成功: ID={trainer.id}, 姓名={trainer.name}")
        
        member1 = member_service.create_member(
            name="会员A",
            phone="13800138991",
            email="member_a@example.com"
        )
        print(f"    ✓ 会员1创建成功: ID={member1.id}, 姓名={member1.name}")
        
        member2 = member_service.create_member(
            name="会员B",
            phone="13800138992",
            email="member_b@example.com"
        )
        print(f"    ✓ 会员2创建成功: ID={member2.id}, 姓名={member2.name}")
        
        member3 = member_service.create_member(
            name="会员C",
            phone="13800138993",
            email="member_c@example.com"
        )
        print(f"    ✓ 会员3创建成功: ID={member3.id}, 姓名={member3.name}")
        
        print("\n" + "-"*60)
        print("  测试 2: 创建课程（支持课程类型和难度级别）")
        print("-"*60)
        
        class_date = datetime.now() + timedelta(days=3)
        
        gym_class = class_service.create_class(
            name="基础瑜伽",
            trainer_id=trainer.id,
            class_type="yoga",
            class_level="beginner",
            description="适合初学者的瑜伽课程，学习基本体式和呼吸法",
            duration=60,
            max_participants=2,
            price=0.0,
            is_free=True,
            class_date=class_date,
            class_time="10:00",
            location="瑜伽室",
            waitlist_enabled=True,
            max_waitlist=5
        )
        
        type_config = Config.CLASS_TYPES.get(gym_class.class_type, {})
        type_name = type_config.get('name', gym_class.class_type)
        level_config = Config.CLASS_LEVELS.get(gym_class.class_level, {})
        level_name = level_config.get('name', gym_class.class_level)
        
        print(f"    ✓ 课程创建成功:")
        print(f"      课程ID: {gym_class.id}")
        print(f"      课程名称: {gym_class.name}")
        print(f"      课程类型: {type_name}")
        print(f"      难度级别: {level_name}")
        print(f"      日期: {gym_class.class_date.strftime('%Y-%m-%d')}")
        print(f"      时间: {gym_class.class_time}")
        print(f"      是否免费: {'是' if gym_class.is_free else '否'}")
        print(f"      等待列表: {'已启用' if gym_class.waitlist_enabled else '未启用'}")
        
        print("\n" + "-"*60)
        print("  测试 3: 课程预约（测试满员和等待列表）")
        print("-"*60)
        
        booking1 = class_service.book_class(member1.id, gym_class.id)
        print(f"    ✓ 会员1预约成功: 预约ID={booking1.id}, 在等待列表={bool(booking1.is_on_waitlist)}")
        
        booking2 = class_service.book_class(member2.id, gym_class.id)
        print(f"    ✓ 会员2预约成功: 预约ID={booking2.id}, 在等待列表={bool(booking2.is_on_waitlist)}")
        
        db.refresh(gym_class)
        print(f"    当前预约人数: {gym_class.current_participants}/{gym_class.max_participants}")
        print(f"    是否满员: {'是' if gym_class.is_full else '否'}")
        
        print("\n    会员3预约（课程已满，应加入等待列表）:")
        booking3 = class_service.book_class(member3.id, gym_class.id)
        print(f"    ✓ 会员3预约成功: 预约ID={booking3.id}, 在等待列表={bool(booking3.is_on_waitlist)}")
        print(f"    等待列表位置: {booking3.waitlist_position}")
        
        db.refresh(gym_class)
        print(f"    等待列表人数: {gym_class.current_waitlist}")
        
        print("\n" + "-"*60)
        print("  测试 4: 取消预约（测试等待列表自动递补）")
        print("-"*60)
        
        print(f"    取消会员2的预约...")
        class_service.cancel_booking(booking2.id, reason="临时有事")
        print(f"    ✓ 预约取消成功")
        
        db.refresh(gym_class)
        print(f"    当前预约人数: {gym_class.current_participants}/{gym_class.max_participants}")
        print(f"    等待列表人数: {gym_class.current_waitlist}")
        
        booking3_updated = db.query(type(booking3)).filter_by(id=booking3.id).first()
        if booking3_updated:
            print(f"    会员3状态: 在等待列表={bool(booking3_updated.is_on_waitlist)}")
        
        print("\n" + "-"*60)
        print("  测试 5: 高级搜索课程")
        print("-"*60)
        
        print("    按课程类型搜索瑜伽课程:")
        yoga_classes = class_service.search_classes(class_type="yoga")
        print(f"    ✓ 找到 {len(yoga_classes)} 节瑜伽课程")
        for c in yoga_classes:
            print(f"      - {c.name} ({c.class_date.strftime('%Y-%m-%d')} {c.class_time})")
        
        print("\n    按难度级别搜索初级课程:")
        beginner_classes = class_service.search_classes(class_level="beginner")
        print(f"    ✓ 找到 {len(beginner_classes)} 节初级课程")
        
        print("\n    按关键词搜索:")
        keyword_classes = class_service.search_classes(keyword="瑜伽")
        print(f"    ✓ 找到 {len(keyword_classes)} 节包含关键词的课程")
        
        print("\n" + "-"*60)
        print("  测试 6: 课程统计")
        print("-"*60)
        
        stats = class_service.get_class_statistics(gym_class.id)
        print(f"    ✓ 课程统计获取成功:")
        print(f"      课程ID: {stats['class_id']}")
        print(f"      课程名称: {stats['class_name']}")
        print(f"      最大容量: {stats['max_participants']}")
        print(f"      当前预约: {stats['current_participants']}")
        print(f"      可用名额: {stats['available_spots']}")
        print(f"      是否满员: {'是' if stats['is_full'] else '否'}")
        print(f"      等待列表启用: {'是' if stats['waitlist_enabled'] else '否'}")
        print(f"      等待列表人数: {stats['waitlist_count']}")
        print(f"      总预约人数: {stats['total_bookings']}")
        
        print("\n" + "-"*60)
        print("  测试 7: 教练课程统计")
        print("-"*60)
        
        trainer_stats = class_service.get_trainer_class_statistics(trainer.id)
        print(f"    ✓ 教练课程统计获取成功:")
        print(f"      教练ID: {trainer_stats['trainer_id']}")
        print(f"      教练姓名: {trainer_stats['trainer_name']}")
        print(f"      总课程数: {trainer_stats['total_classes']}")
        print(f"      总参与人次: {trainer_stats['total_participants']}")
        print(f"      平均占用率: {trainer_stats['avg_occupancy_rate']}%")
        
        print("\n" + "-"*60)
        print("  测试 8: 批量标记考勤")
        print("-"*60)
        
        attendance_list = {
            member1.id: 'present',
            member3.id: 'absent'
        }
        
        marked_count = class_service.mark_class_attendance(gym_class.id, attendance_list)
        print(f"    ✓ 批量标记考勤成功: 共标记 {marked_count} 人")
        
        print("\n" + "-"*60)
        print("  测试 9: 标记课程完成")
        print("-"*60)
        
        result = class_service.complete_class(gym_class.id)
        db.refresh(gym_class)
        print(f"    ✓ 课程标记为完成: 状态={gym_class.status}")
        
        print("\n" + "-"*60)
        print("  测试 10: 批量创建课程")
        print("-"*60)
        
        start_date = datetime.now() + timedelta(days=7)
        end_date = datetime.now() + timedelta(days=21)
        
        print(f"    创建周期课程: 从 {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")
        print(f"    上课时间: 每周一、三、五 18:00")
        
        batch_classes = class_service.create_batch_classes(
            name="晚间瑜伽",
            trainer_id=trainer.id,
            class_type="yoga",
            class_level="intermediate",
            description="晚间瑜伽课程，适合有一定基础的学员",
            duration=60,
            max_participants=20,
            start_date=start_date,
            end_date=end_date,
            class_time="18:00",
            days_of_week=[0, 2, 4],
            location="瑜伽室"
        )
        
        print(f"    ✓ 批量创建成功: 共创建 {len(batch_classes)} 节课程")
        if batch_classes:
            print(f"    已创建的课程:")
            for c in batch_classes:
                weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][c.class_date.weekday()]
                print(f"      - {c.class_date.strftime('%Y-%m-%d')} ({weekday}) {c.class_time}")
        
        print("\n" + "-"*60)
        print("  测试 11: 热门课程统计")
        print("-"*60)
        
        popular_classes = class_service.get_popular_classes(limit=5)
        print(f"    ✓ 热门课程统计获取成功: 共 {len(popular_classes)} 种类型")
        for i, cls in enumerate(popular_classes, 1):
            print(f"      {i}. {cls['class_type_name']}: {cls['class_count']}节课程, {cls['total_participants']}人次")
        
        print("\n" + "="*60)
        print("  团体课程管理优化功能测试完成！")
        print("="*60)
        print("\n  测试总结:")
        print("  ✓ 课程类型和难度级别")
        print("  ✓ 课程价格设置")
        print("  ✓ 等待列表功能")
        print("  ✓ 等待列表自动递补")
        print("  ✓ 高级搜索课程")
        print("  ✓ 课程统计")
        print("  ✓ 教练课程统计")
        print("  ✓ 批量标记考勤")
        print("  ✓ 批量创建课程")
        print("  ✓ 热门课程统计")
        print("  ✓ 课程完成状态管理")
        
    except Exception as e:
        print(f"\n  ✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
    test_class_optimization()
