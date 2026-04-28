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

def print_header(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_menu(options):
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    print("  0. 返回上一级")
    print("="*60)

def get_input(prompt, required=True):
    while True:
        value = input(f"  {prompt}: ").strip()
        if value or not required:
            return value
        print("  此字段为必填项，请重新输入。")

def get_date_input(prompt, required=True):
    while True:
        date_str = input(f"  {prompt} (格式: YYYY-MM-DD): ").strip()
        if not date_str and not required:
            return None
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print("  日期格式无效，请使用 YYYY-MM-DD 格式。")

def get_time_input(prompt, required=True):
    while True:
        time_str = input(f"  {prompt} (格式: HH:MM): ").strip()
        if not time_str and not required:
            return None
        try:
            datetime.strptime(time_str, "%H:%M")
            return time_str
        except ValueError:
            print("  时间格式无效，请使用 HH:MM 格式。")

def get_int_input(prompt, min_value=None, max_value=None, required=True):
    while True:
        value_str = input(f"  {prompt}: ").strip()
        if not value_str and not required:
            return None
        try:
            value = int(value_str)
            if min_value is not None and value < min_value:
                print(f"  数值不能小于 {min_value}。")
                continue
            if max_value is not None and value > max_value:
                print(f"  数值不能大于 {max_value}。")
                continue
            return value
        except ValueError:
            print("  请输入有效的整数。")

def get_float_input(prompt, min_value=None, max_value=None, required=True):
    while True:
        value_str = input(f"  {prompt}: ").strip()
        if not value_str and not required:
            return None
        try:
            value = float(value_str)
            if min_value is not None and value < min_value:
                print(f"  数值不能小于 {min_value}。")
                continue
            if max_value is not None and value > max_value:
                print(f"  数值不能大于 {max_value}。")
                continue
            return value
        except ValueError:
            print("  请输入有效的数值。")

def member_menu(db):
    member_service = MemberService(db)
    
    while True:
        print_header("会员管理")
        options = [
            "新增会员",
            "查看所有会员",
            "按手机号查找会员",
            "更新会员信息",
            "购买会员卡",
            "查看会员会员卡",
            "检查会员有效期"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增会员")
            name = get_input("姓名")
            phone = get_input("手机号")
            email = get_input("邮箱 (可选)", required=False)
            gender = get_input("性别 (男/女) (可选)", required=False)
            birthday = get_date_input("生日 (可选)", required=False)
            address = get_input("地址 (可选)", required=False)
            
            try:
                member = member_service.create_member(
                    name=name,
                    phone=phone,
                    email=email,
                    gender=gender,
                    birthday=birthday,
                    address=address
                )
                print(f"\n  会员创建成功！会员ID: {member.id}, 姓名: {member.name}")
            except Exception as e:
                print(f"\n  创建会员失败: {e}")
        
        elif choice == 2:
            print_header("所有会员列表")
            members = member_service.get_all_members()
            
            if not members:
                print("  暂无会员数据。")
            else:
                print(f"  {'ID':<5} {'姓名':<15} {'手机号':<15} {'状态':<10} {'注册日期':<20}")
                print("  " + "-"*70)
                for member in members:
                    join_date = member.join_date.strftime("%Y-%m-%d %H:%M") if member.join_date else ""
                    print(f"  {member.id:<5} {member.name:<15} {member.phone:<15} {member.status:<10} {join_date:<20}")
        
        elif choice == 3:
            print_header("按手机号查找会员")
            phone = get_input("请输入手机号")
            member = member_service.get_member_by_phone(phone)
            
            if member:
                print(f"\n  会员信息:")
                print(f"  ID: {member.id}")
                print(f"  姓名: {member.name}")
                print(f"  手机号: {member.phone}")
                print(f"  邮箱: {member.email or '无'}")
                print(f"  性别: {member.gender or '无'}")
                print(f"  生日: {member.birthday.strftime('%Y-%m-%d') if member.birthday else '无'}")
                print(f"  地址: {member.address or '无'}")
                print(f"  状态: {member.status}")
                print(f"  注册日期: {member.join_date.strftime('%Y-%m-%d %H:%M') if member.join_date else '无'}")
            else:
                print(f"\n  未找到手机号为 {phone} 的会员。")
        
        elif choice == 4:
            print_header("更新会员信息")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            print(f"\n  当前信息:")
            print(f"  姓名: {member.name}")
            print(f"  邮箱: {member.email or '无'}")
            print(f"  性别: {member.gender or '无'}")
            print(f"  地址: {member.address or '无'}")
            print(f"  状态: {member.status}")
            
            print("\n  请输入新的信息（留空表示不修改）:")
            name = input("  姓名: ").strip() or member.name
            email = input("  邮箱: ").strip()
            gender = input("  性别 (男/女): ").strip()
            address = input("  地址: ").strip()
            status = input("  状态 (active/inactive): ").strip()
            
            update_data = {}
            if name:
                update_data['name'] = name
            if email:
                update_data['email'] = email
            if gender:
                update_data['gender'] = gender
            if address:
                update_data['address'] = address
            if status:
                update_data['status'] = status
            
            try:
                updated_member = member_service.update_member(member_id, **update_data)
                print(f"\n  会员信息更新成功！")
            except Exception as e:
                print(f"\n  更新会员信息失败: {e}")
        
        elif choice == 5:
            print_header("购买会员卡")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            print(f"\n  会员信息: {member.name} ({member.phone})")
            print("\n  可用会员卡类型:")
            for key, config in Config.MEMBERSHIP_TYPES.items():
                print(f"  {key}: {config['name']} - {config['price']}元 ({config['duration_days']}天)")
            
            membership_type = get_input("请选择会员卡类型")
            
            if membership_type not in Config.MEMBERSHIP_TYPES:
                print(f"\n  无效的会员卡类型。")
                continue
            
            start_date = get_date_input("开始日期 (可选，默认为今天)", required=False)
            
            try:
                membership = member_service.purchase_membership(
                    member_id=member_id,
                    membership_type=membership_type,
                    start_date=start_date
                )
                membership_config = Config.MEMBERSHIP_TYPES[membership_type]
                print(f"\n  会员卡购买成功！")
                print(f"  会员卡类型: {membership_config['name']}")
                print(f"  开始日期: {membership.start_date.strftime('%Y-%m-%d')}")
                print(f"  结束日期: {membership.end_date.strftime('%Y-%m-%d')}")
                print(f"  价格: {membership.price}元")
            except Exception as e:
                print(f"\n  购买会员卡失败: {e}")
        
        elif choice == 6:
            print_header("查看会员会员卡")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            memberships = member_service.get_member_memberships(member_id)
            
            if not memberships:
                print(f"\n  该会员暂无会员卡记录。")
            else:
                print(f"\n  会员 {member.name} 的会员卡记录:")
                print(f"  {'ID':<5} {'类型':<15} {'开始日期':<15} {'结束日期':<15} {'价格':<10} {'状态':<10}")
                print("  " + "-"*75)
                for membership in memberships:
                    membership_config = Config.MEMBERSHIP_TYPES.get(membership.membership_type, {})
                    membership_name = membership_config.get('name', membership.membership_type)
                    start_date = membership.start_date.strftime("%Y-%m-%d") if membership.start_date else ""
                    end_date = membership.end_date.strftime("%Y-%m-%d") if membership.end_date else ""
                    print(f"  {membership.id:<5} {membership_name:<15} {start_date:<15} {end_date:<15} {membership.price:<10} {membership.status:<10}")
        
        elif choice == 7:
            print_header("检查会员有效期")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            is_valid = member_service.check_membership_validity(member_id)
            
            if is_valid:
                print(f"\n  会员 {member.name} 的会员卡有效。")
                active_memberships = member_service.get_member_memberships(member_id, status='active')
                print(f"\n  有效会员卡信息:")
                for membership in active_memberships:
                    membership_config = Config.MEMBERSHIP_TYPES.get(membership.membership_type, {})
                    membership_name = membership_config.get('name', membership.membership_type)
                    print(f"  - {membership_name}: 有效期至 {membership.end_date.strftime('%Y-%m-%d')}")
            else:
                print(f"\n  会员 {member.name} 没有有效会员卡。")

def trainer_menu(db):
    trainer_service = TrainerService(db)
    member_service = MemberService(db)
    
    while True:
        print_header("私教管理")
        options = [
            "新增教练",
            "查看所有教练",
            "按手机号查找教练",
            "更新教练信息",
            "创建私教课程",
            "查看教练课程安排",
            "查看会员私教课程",
            "取消私教课程"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增教练")
            name = get_input("姓名")
            phone = get_input("手机号")
            email = get_input("邮箱 (可选)", required=False)
            gender = get_input("性别 (男/女) (可选)", required=False)
            
            print("\n  可用教练等级:")
            for key, config in Config.TRAINER_LEVELS.items():
                print(f"  {key}: {config['name']} - 时薪 {config['hourly_rate']}元")
            
            level = get_input("请选择教练等级")
            hourly_rate = get_float_input("时薪 (可选，按等级默认)", min_value=0, required=False)
            specialty = get_input("专长 (可选)", required=False)
            bio = get_input("简介 (可选)", required=False)
            
            try:
                trainer = trainer_service.create_trainer(
                    name=name,
                    phone=phone,
                    email=email,
                    gender=gender,
                    level=level,
                    hourly_rate=hourly_rate,
                    specialty=specialty,
                    bio=bio
                )
                print(f"\n  教练创建成功！教练ID: {trainer.id}, 姓名: {trainer.name}")
            except Exception as e:
                print(f"\n  创建教练失败: {e}")
        
        elif choice == 2:
            print_header("所有教练列表")
            trainers = trainer_service.get_all_trainers()
            
            if not trainers:
                print("  暂无教练数据。")
            else:
                print(f"  {'ID':<5} {'姓名':<15} {'手机号':<15} {'等级':<15} {'时薪':<10} {'状态':<10}")
                print("  " + "-"*75)
                for trainer in trainers:
                    level_config = Config.TRAINER_LEVELS.get(trainer.level, {})
                    level_name = level_config.get('name', trainer.level)
                    print(f"  {trainer.id:<5} {trainer.name:<15} {trainer.phone:<15} {level_name:<15} {trainer.hourly_rate:<10} {trainer.status:<10}")
        
        elif choice == 3:
            print_header("按手机号查找教练")
            phone = get_input("请输入手机号")
            trainer = trainer_service.get_trainer_by_phone(phone)
            
            if trainer:
                print(f"\n  教练信息:")
                print(f"  ID: {trainer.id}")
                print(f"  姓名: {trainer.name}")
                print(f"  手机号: {trainer.phone}")
                print(f"  邮箱: {trainer.email or '无'}")
                print(f"  性别: {trainer.gender or '无'}")
                
                level_config = Config.TRAINER_LEVELS.get(trainer.level, {})
                level_name = level_config.get('name', trainer.level)
                print(f"  等级: {level_name}")
                print(f"  时薪: {trainer.hourly_rate}元/小时")
                print(f"  专长: {trainer.specialty or '无'}")
                print(f"  简介: {trainer.bio or '无'}")
                print(f"  状态: {trainer.status}")
            else:
                print(f"\n  未找到手机号为 {phone} 的教练。")
        
        elif choice == 4:
            print_header("更新教练信息")
            trainer_id = get_int_input("请输入教练ID", min_value=1)
            trainer = trainer_service.get_trainer_by_id(trainer_id)
            
            if not trainer:
                print(f"\n  未找到ID为 {trainer_id} 的教练。")
                continue
            
            level_config = Config.TRAINER_LEVELS.get(trainer.level, {})
            level_name = level_config.get('name', trainer.level)
            
            print(f"\n  当前信息:")
            print(f"  姓名: {trainer.name}")
            print(f"  邮箱: {trainer.email or '无'}")
            print(f"  等级: {level_name}")
            print(f"  时薪: {trainer.hourly_rate}")
            print(f"  专长: {trainer.specialty or '无'}")
            print(f"  状态: {trainer.status}")
            
            print("\n  请输入新的信息（留空表示不修改）:")
            name = input("  姓名: ").strip() or trainer.name
            email = input("  邮箱: ").strip()
            
            print("\n  可用教练等级:")
            for key, config in Config.TRAINER_LEVELS.items():
                print(f"  {key}: {config['name']} - 时薪 {config['hourly_rate']}元")
            level = input("  等级: ").strip()
            
            hourly_rate_str = input("  时薪: ").strip()
            hourly_rate = float(hourly_rate_str) if hourly_rate_str else trainer.hourly_rate
            
            specialty = input("  专长: ").strip()
            status = input("  状态 (active/inactive): ").strip()
            
            update_data = {}
            if name:
                update_data['name'] = name
            if email:
                update_data['email'] = email
            if level:
                update_data['level'] = level
            if hourly_rate:
                update_data['hourly_rate'] = hourly_rate
            if specialty:
                update_data['specialty'] = specialty
            if status:
                update_data['status'] = status
            
            try:
                updated_trainer = trainer_service.update_trainer(trainer_id, **update_data)
                print(f"\n  教练信息更新成功！")
            except Exception as e:
                print(f"\n  更新教练信息失败: {e}")
        
        elif choice == 5:
            print_header("创建私教课程")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            trainer_id = get_int_input("请输入教练ID", min_value=1)
            trainer = trainer_service.get_trainer_by_id(trainer_id)
            
            if not trainer:
                print(f"\n  未找到ID为 {trainer_id} 的教练。")
                continue
            
            lesson_date = get_date_input("课程日期")
            start_time = get_time_input("开始时间")
            end_time = get_time_input("结束时间")
            duration = get_int_input("课程时长（分钟）", min_value=30, max_value=180, required=False) or 60
            notes = get_input("备注 (可选)", required=False)
            
            try:
                booking = trainer_service.create_private_lesson(
                    member_id=member_id,
                    trainer_id=trainer_id,
                    lesson_date=lesson_date,
                    start_time=start_time,
                    end_time=end_time,
                    duration=duration,
                    notes=notes
                )
                print(f"\n  私教课程创建成功！")
                print(f"  课程ID: {booking.id}")
                print(f"  会员: {member.name}")
                print(f"  教练: {trainer.name}")
                print(f"  课程日期: {booking.lesson_date.strftime('%Y-%m-%d')}")
                print(f"  时间: {booking.start_time} - {booking.end_time}")
                print(f"  时长: {booking.duration}分钟")
                print(f"  价格: {booking.price}元")
            except Exception as e:
                print(f"\n  创建私教课程失败: {e}")
        
        elif choice == 6:
            print_header("查看教练课程安排")
            trainer_id = get_int_input("请输入教练ID", min_value=1)
            trainer = trainer_service.get_trainer_by_id(trainer_id)
            
            if not trainer:
                print(f"\n  未找到ID为 {trainer_id} 的教练。")
                continue
            
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            bookings = trainer_service.get_trainer_bookings(
                trainer_id=trainer_id,
                start_date=start_date,
                end_date=end_date
            )
            
            if not bookings:
                print(f"\n  教练 {trainer.name} 暂无课程安排。")
            else:
                print(f"\n  教练 {trainer.name} 的课程安排:")
                print(f"  {'ID':<5} {'会员':<15} {'日期':<15} {'时间':<20} {'价格':<10} {'状态':<10}")
                print("  " + "-"*80)
                for booking in bookings:
                    member = member_service.get_member_by_id(booking.member_id)
                    member_name = member.name if member else "未知"
                    date_str = booking.lesson_date.strftime("%Y-%m-%d") if booking.lesson_date else ""
                    time_str = f"{booking.start_time} - {booking.end_time}"
                    print(f"  {booking.id:<5} {member_name:<15} {date_str:<15} {time_str:<20} {booking.price:<10} {booking.status:<10}")
        
        elif choice == 7:
            print_header("查看会员私教课程")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            bookings = trainer_service.get_member_private_lessons(member_id)
            
            if not bookings:
                print(f"\n  会员 {member.name} 暂无私教课程记录。")
            else:
                print(f"\n  会员 {member.name} 的私教课程记录:")
                print(f"  {'ID':<5} {'教练':<15} {'日期':<15} {'时间':<20} {'价格':<10} {'状态':<10}")
                print("  " + "-"*80)
                for booking in bookings:
                    trainer = trainer_service.get_trainer_by_id(booking.trainer_id)
                    trainer_name = trainer.name if trainer else "未知"
                    date_str = booking.lesson_date.strftime("%Y-%m-%d") if booking.lesson_date else ""
                    time_str = f"{booking.start_time} - {booking.end_time}"
                    print(f"  {booking.id:<5} {trainer_name:<15} {date_str:<15} {time_str:<20} {booking.price:<10} {booking.status:<10}")
        
        elif choice == 8:
            print_header("取消私教课程")
            booking_id = get_int_input("请输入课程预约ID", min_value=1)
            
            try:
                result = trainer_service.cancel_private_lesson(booking_id)
                print(f"\n  私教课程取消成功！")
            except Exception as e:
                print(f"\n  取消私教课程失败: {e}")

def class_menu(db):
    class_service = ClassService(db)
    trainer_service = TrainerService(db)
    member_service = MemberService(db)
    
    while True:
        print_header("团体课程管理")
        options = [
            "新增课程",
            "批量创建课程",
            "查看所有课程",
            "高级搜索课程",
            "预约课程",
            "查看课程详情",
            "查看课程等待列表",
            "取消课程",
            "取消预约",
            "标记考勤",
            "批量标记考勤",
            "查看课程统计",
            "查看教练课程统计",
            "查看热门课程",
            "标记课程完成"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增课程")
            name = get_input("课程名称")
            trainer_id = get_int_input("教练ID", min_value=1)
            
            print("\n  可用课程类型:")
            for key, config in Config.CLASS_TYPES.items():
                print(f"  {key}: {config['name']}")
            class_type = get_input("请选择课程类型 (可选)", required=False)
            
            print("\n  可用难度级别:")
            for key, config in Config.CLASS_LEVELS.items():
                print(f"  {key}: {config['name']} - {config['description']}")
            class_level = get_input("请选择难度级别 (可选，默认 all_levels)", required=False) or 'all_levels'
            
            description = get_input("课程描述 (可选)", required=False)
            duration = get_int_input("课程时长（分钟）", min_value=30, max_value=180, required=False) or 60
            max_participants = get_int_input("最大参与人数", min_value=1, max_value=100, required=False) or 20
            
            is_free_choice = get_input("是否免费课程? (y/n，默认 y)", required=False)
            is_free = is_free_choice.lower() != 'n' if is_free_choice else True
            
            price = 0.0
            if not is_free:
                price = get_float_input("课程价格", min_value=0)
            
            waitlist_choice = get_input("是否启用等待列表? (y/n，默认 n)", required=False)
            waitlist_enabled = waitlist_choice.lower() == 'y'
            max_waitlist = 10
            if waitlist_enabled:
                max_waitlist = get_int_input("等待列表最大人数", min_value=1, max_value=50, required=False) or 10
            
            class_date = get_date_input("课程日期")
            class_time = get_time_input("课程时间")
            location = get_input("上课地点 (可选)", required=False)
            
            try:
                gym_class = class_service.create_class(
                    name=name,
                    trainer_id=trainer_id,
                    class_type=class_type if class_type else None,
                    class_level=class_level,
                    description=description,
                    duration=duration,
                    max_participants=max_participants,
                    price=price,
                    is_free=is_free,
                    class_date=class_date,
                    class_time=class_time,
                    location=location,
                    waitlist_enabled=waitlist_enabled,
                    max_waitlist=max_waitlist
                )
                trainer = trainer_service.get_trainer_by_id(trainer_id)
                trainer_name = trainer.name if trainer else "未知"
                
                type_config = Config.CLASS_TYPES.get(class_type, {}) if class_type else {}
                type_name = type_config.get('name', '未分类')
                level_config = Config.CLASS_LEVELS.get(class_level, {})
                level_name = level_config.get('name', class_level)
                
                print(f"\n  课程创建成功！")
                print(f"  课程ID: {gym_class.id}")
                print(f"  课程名称: {gym_class.name}")
                print(f"  课程类型: {type_name}")
                print(f"  难度级别: {level_name}")
                print(f"  教练: {trainer_name}")
                print(f"  日期: {gym_class.class_date.strftime('%Y-%m-%d')}")
                print(f"  时间: {gym_class.class_time}")
                print(f"  时长: {gym_class.duration}分钟")
                print(f"  价格: {'免费' if gym_class.is_free else f'{gym_class.price}元'}")
                print(f"  地点: {gym_class.location or '未指定'}")
                print(f"  最大参与人数: {gym_class.max_participants}")
                print(f"  等待列表: {'已启用' if gym_class.waitlist_enabled else '未启用'}")
            except Exception as e:
                print(f"\n  创建课程失败: {e}")
        
        elif choice == 2:
            print_header("批量创建课程")
            name = get_input("课程名称")
            trainer_id = get_int_input("教练ID", min_value=1)
            
            print("\n  可用课程类型:")
            for key, config in Config.CLASS_TYPES.items():
                print(f"  {key}: {config['name']}")
            class_type = get_input("请选择课程类型 (可选)", required=False)
            
            print("\n  可用难度级别:")
            for key, config in Config.CLASS_LEVELS.items():
                print(f"  {key}: {config['name']}")
            class_level = get_input("请选择难度级别 (可选，默认 all_levels)", required=False) or 'all_levels'
            
            description = get_input("课程描述 (可选)", required=False)
            duration = get_int_input("课程时长（分钟）", min_value=30, max_value=180, required=False) or 60
            max_participants = get_int_input("最大参与人数", min_value=1, max_value=100, required=False) or 20
            
            start_date = get_date_input("开始日期")
            end_date = get_date_input("结束日期")
            
            print("\n  选择上课的星期几（可多选，用逗号分隔）:")
            print("  0: 周一, 1: 周二, 2: 周三, 3: 周四, 4: 周五, 5: 周六, 6: 周日")
            days_input = get_input("请输入星期几的数字（例如：1,3,5 表示周二、周四、周六）")
            
            try:
                days_of_week = [int(day.strip()) for day in days_input.split(',')]
                for day in days_of_week:
                    if day < 0 or day > 6:
                        raise ValueError(f"星期几必须在 0-6 之间，输入值: {day}")
            except ValueError as e:
                print(f"\n  输入错误: {e}")
                continue
            
            class_time = get_time_input("课程时间")
            location = get_input("上课地点 (可选)", required=False)
            
            try:
                created_classes = class_service.create_batch_classes(
                    name=name,
                    trainer_id=trainer_id,
                    class_type=class_type if class_type else None,
                    class_level=class_level,
                    description=description,
                    duration=duration,
                    max_participants=max_participants,
                    start_date=start_date,
                    end_date=end_date,
                    class_time=class_time,
                    days_of_week=days_of_week,
                    location=location
                )
                
                print(f"\n  批量创建完成！")
                print(f"  成功创建 {len(created_classes)} 节课程")
                if created_classes:
                    print(f"\n  创建的课程列表:")
                    for gym_class in created_classes[:10]:
                        print(f"    - {gym_class.class_date.strftime('%Y-%m-%d')} {gym_class.class_time}")
                    if len(created_classes) > 10:
                        print(f"    ... 还有 {len(created_classes) - 10} 节课程")
            except Exception as e:
                print(f"\n  批量创建课程失败: {e}")
        
        elif choice == 3:
            print_header("所有课程列表")
            
            print("\n  筛选条件（留空表示不筛选）:")
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            print("\n  课程状态:")
            print("  1. 所有状态")
            print("  2. 已排定 (scheduled)")
            print("  3. 已完成 (completed)")
            print("  4. 已取消 (cancelled)")
            status_choice = get_int_input("请选择状态 (可选，输入0跳过)", 0, 4, required=False)
            
            status_map = {2: 'scheduled', 3: 'completed', 4: 'cancelled'}
            status = status_map.get(status_choice)
            
            is_full_choice = get_input("是否只显示满员课程? (y/n，默认 n)", required=False)
            is_full = is_full_choice.lower() == 'y' if is_full_choice else None
            
            classes = class_service.get_all_classes(
                status=status,
                start_date=start_date,
                end_date=end_date,
                is_full=is_full
            )
            
            if not classes:
                print("  暂无课程数据。")
            else:
                print(f"\n  课程列表 (共 {len(classes)} 节):")
                print(f"  {'ID':<5} {'名称':<18} {'类型':<12} {'难度':<10} {'日期':<12} {'时间':<8} {'人数':<10} {'状态':<10}")
                print("  " + "-"*100)
                for gym_class in classes:
                    trainer = trainer_service.get_trainer_by_id(gym_class.trainer_id)
                    trainer_name = trainer.name if trainer else "未知"
                    
                    type_config = Config.CLASS_TYPES.get(gym_class.class_type, {}) if gym_class.class_type else {}
                    type_name = type_config.get('name', '-')[:10]
                    level_config = Config.CLASS_LEVELS.get(gym_class.class_level, {})
                    level_name = level_config.get('name', gym_class.class_level)[:8]
                    
                    date_str = gym_class.class_date.strftime("%m-%d") if gym_class.class_date else ""
                    participants_str = f"{gym_class.current_participants}/{gym_class.max_participants}"
                    
                    status_text = {
                        'scheduled': '已排定',
                        'completed': '已完成',
                        'cancelled': '已取消'
                    }.get(gym_class.status, gym_class.status)
                    
                    print(f"  {gym_class.id:<5} {gym_class.name[:16]:<18} {type_name:<12} {level_name:<10} {date_str:<12} {gym_class.class_time:<8} {participants_str:<10} {status_text:<10}")
        
        elif choice == 4:
            print_header("高级搜索课程")
            
            print("\n  搜索条件（留空表示不限制）:")
            keyword = get_input("关键词（课程名称或描述）", required=False)
            
            print("\n  可用课程类型:")
            for key, config in Config.CLASS_TYPES.items():
                print(f"  {key}: {config['name']}")
            class_type = get_input("课程类型 (可选)", required=False)
            
            print("\n  可用难度级别:")
            for key, config in Config.CLASS_LEVELS.items():
                print(f"  {key}: {config['name']}")
            class_level = get_input("难度级别 (可选)", required=False)
            
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            min_price = get_float_input("最低价格 (可选)", min_value=0, required=False)
            max_price = get_float_input("最高价格 (可选)", min_value=0, required=False)
            
            is_full_choice = get_input("是否只显示未满员课程? (y/n，默认 n)", required=False)
            is_full = None
            if is_full_choice:
                is_full = not (is_full_choice.lower() == 'y')
            
            try:
                classes = class_service.search_classes(
                    keyword=keyword if keyword else None,
                    class_type=class_type if class_type else None,
                    class_level=class_level if class_level else None,
                    start_date=start_date,
                    end_date=end_date,
                    min_price=min_price,
                    max_price=max_price,
                    is_full=is_full
                )
                
                if not classes:
                    print(f"\n  未找到符合条件的课程。")
                else:
                    print(f"\n  搜索结果 (共 {len(classes)} 节课程):")
                    print(f"  {'ID':<5} {'名称':<18} {'类型':<12} {'难度':<10} {'日期':<12} {'时间':<8} {'价格':<10} {'人数':<10}")
                    print("  " + "-"*100)
                    for gym_class in classes:
                        type_config = Config.CLASS_TYPES.get(gym_class.class_type, {}) if gym_class.class_type else {}
                        type_name = type_config.get('name', '-')[:10]
                        level_config = Config.CLASS_LEVELS.get(gym_class.class_level, {})
                        level_name = level_config.get('name', gym_class.class_level)[:8]
                        
                        date_str = gym_class.class_date.strftime("%m-%d") if gym_class.class_date else ""
                        price_str = "免费" if gym_class.is_free else f"{gym_class.price}元"
                        participants_str = f"{gym_class.current_participants}/{gym_class.max_participants}"
                        
                        print(f"  {gym_class.id:<5} {gym_class.name[:16]:<18} {type_name:<12} {level_name:<10} {date_str:<12} {gym_class.class_time:<8} {price_str:<10} {participants_str:<10}")
            except Exception as e:
                print(f"\n  搜索课程失败: {e}")
        
        elif choice == 5:
            print_header("预约课程")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            class_id = get_int_input("请输入课程ID", min_value=1)
            gym_class = class_service.get_class_by_id(class_id)
            
            if not gym_class:
                print(f"\n  未找到ID为 {class_id} 的课程。")
                continue
            
            try:
                booking = class_service.book_class(member_id, class_id)
                
                if booking.is_on_waitlist:
                    print(f"\n  课程已满，已加入等待列表！")
                    print(f"  等待列表位置: {booking.waitlist_position}")
                else:
                    print(f"\n  课程预约成功！")
                
                print(f"  预约ID: {booking.id}")
                print(f"  会员: {member.name}")
                print(f"  课程: {gym_class.name}")
                print(f"  日期: {gym_class.class_date.strftime('%Y-%m-%d')}")
                print(f"  时间: {gym_class.class_time}")
            except Exception as e:
                print(f"\n  预约课程失败: {e}")
        
        elif choice == 6:
            print_header("查看课程详情")
            class_id = get_int_input("请输入课程ID", min_value=1)
            gym_class = class_service.get_class_by_id(class_id)
            
            if not gym_class:
                print(f"\n  未找到ID为 {class_id} 的课程。")
                continue
            
            trainer = trainer_service.get_trainer_by_id(gym_class.trainer_id)
            trainer_name = trainer.name if trainer else "未知"
            
            type_config = Config.CLASS_TYPES.get(gym_class.class_type, {}) if gym_class.class_type else {}
            type_name = type_config.get('name', '未分类')
            level_config = Config.CLASS_LEVELS.get(gym_class.class_level, {})
            level_name = level_config.get('name', gym_class.class_level)
            
            status_text = {
                'scheduled': '已排定',
                'completed': '已完成',
                'cancelled': '已取消'
            }.get(gym_class.status, gym_class.status)
            
            print(f"\n  课程详情:")
            print(f"  课程ID: {gym_class.id}")
            print(f"  课程名称: {gym_class.name}")
            print(f"  课程类型: {type_name}")
            print(f"  难度级别: {level_name}")
            print(f"  教练: {trainer_name}")
            print(f"  日期: {gym_class.class_date.strftime('%Y-%m-%d')}")
            print(f"  时间: {gym_class.class_time}")
            print(f"  时长: {gym_class.duration}分钟")
            print(f"  价格: {'免费' if gym_class.is_free else f'{gym_class.price}元'}")
            print(f"  地点: {gym_class.location or '未指定'}")
            print(f"  状态: {status_text}")
            print(f"\n  预约情况:")
            print(f"  最大参与人数: {gym_class.max_participants}")
            print(f"  当前预约人数: {gym_class.current_participants}")
            print(f"  可用名额: {gym_class.available_spots}")
            print(f"  是否满员: {'是' if gym_class.is_full else '否'}")
            
            if gym_class.waitlist_enabled:
                print(f"\n  等待列表:")
                print(f"  等待列表最大人数: {gym_class.max_waitlist}")
                print(f"  当前等待列表人数: {gym_class.current_waitlist}")
            
            bookings = class_service.get_class_bookings(class_id, status='confirmed', include_waitlist=False)
            
            if bookings:
                print(f"\n  预约列表 ({len(bookings)} 人):")
                print(f"  {'预约ID':<8} {'会员':<15} {'预约时间':<20} {'考勤':<10}")
                print("  " + "-"*60)
                for booking in bookings:
                    member = member_service.get_member_by_id(booking.member_id)
                    member_name = member.name if member else "未知"
                    booking_time = booking.booking_date.strftime("%Y-%m-%d %H:%M") if booking.booking_date else ""
                    
                    attendance_text = {
                        'pending': '未确认',
                        'present': '出席',
                        'absent': '缺席'
                    }.get(booking.attendance_status, booking.attendance_status)
                    
                    print(f"  {booking.id:<8} {member_name:<15} {booking_time:<20} {attendance_text:<10}")
            
            waitlist = class_service.get_waitlist(class_id)
            if waitlist:
                print(f"\n  等待列表 ({len(waitlist)} 人):")
                print(f"  {'位置':<6} {'会员':<15} {'预约时间':<20}")
                print("  " + "-"*45)
                for booking in waitlist:
                    member = member_service.get_member_by_id(booking.member_id)
                    member_name = member.name if member else "未知"
                    booking_time = booking.booking_date.strftime("%Y-%m-%d %H:%M") if booking.booking_date else ""
                    print(f"  {booking.waitlist_position:<6} {member_name:<15} {booking_time:<20}")
        
        elif choice == 7:
            print_header("查看课程等待列表")
            class_id = get_int_input("请输入课程ID", min_value=1)
            gym_class = class_service.get_class_by_id(class_id)
            
            if not gym_class:
                print(f"\n  未找到ID为 {class_id} 的课程。")
                continue
            
            if not gym_class.waitlist_enabled:
                print(f"\n  该课程未启用等待列表。")
                continue
            
            waitlist = class_service.get_waitlist(class_id)
            
            if not waitlist:
                print(f"\n  该课程等待列表为空。")
                print(f"  当前等待列表人数: {gym_class.current_waitlist}/{gym_class.max_waitlist}")
            else:
                print(f"\n  等待列表 ({gym_class.current_waitlist}/{gym_class.max_waitlist} 人):")
                print(f"  {'位置':<6} {'会员':<15} {'手机号':<15} {'预约时间':<20}")
                print("  " + "-"*60)
                for booking in waitlist:
                    member = member_service.get_member_by_id(booking.member_id)
                    member_name = member.name if member else "未知"
                    member_phone = member.phone if member else "-"
                    booking_time = booking.booking_date.strftime("%Y-%m-%d %H:%M") if booking.booking_date else ""
                    print(f"  {booking.waitlist_position:<6} {member_name:<15} {member_phone:<15} {booking_time:<20}")
        
        elif choice == 8:
            print_header("取消课程")
            class_id = get_int_input("请输入课程ID", min_value=1)
            reason = get_input("取消原因 (可选)", required=False)
            
            try:
                result = class_service.cancel_class(class_id, reason)
                print(f"\n  课程取消成功！")
            except Exception as e:
                print(f"\n  取消课程失败: {e}")
        
        elif choice == 9:
            print_header("取消预约")
            booking_id = get_int_input("请输入预约ID", min_value=1)
            reason = get_input("取消原因 (可选)", required=False)
            
            try:
                result = class_service.cancel_booking(booking_id, reason)
                print(f"\n  预约取消成功！")
            except Exception as e:
                print(f"\n  取消预约失败: {e}")
        
        elif choice == 10:
            print_header("标记考勤")
            booking_id = get_int_input("请输入预约ID", min_value=1)
            
            print("\n  考勤状态:")
            print("  1. 出席 (present)")
            print("  2. 缺席 (absent)")
            
            attendance_choice = get_int_input("请选择考勤状态", 1, 2)
            attendance_status = 'present' if attendance_choice == 1 else 'absent'
            
            try:
                booking = class_service.mark_attendance(booking_id, attendance_status)
                status_text = "出席" if attendance_status == 'present' else "缺席"
                print(f"\n  考勤标记成功！状态: {status_text}")
            except Exception as e:
                print(f"\n  标记考勤失败: {e}")
        
        elif choice == 11:
            print_header("批量标记考勤")
            class_id = get_int_input("请输入课程ID", min_value=1)
            gym_class = class_service.get_class_by_id(class_id)
            
            if not gym_class:
                print(f"\n  未找到ID为 {class_id} 的课程。")
                continue
            
            bookings = class_service.get_class_bookings(class_id, status='confirmed', include_waitlist=False)
            
            if not bookings:
                print(f"\n  该课程暂无预约记录。")
                continue
            
            print(f"\n  课程预约列表:")
            print(f"  {'序号':<6} {'会员':<15} {'当前状态':<10}")
            print("  " + "-"*35)
            
            attendance_list = {}
            for i, booking in enumerate(bookings, 1):
                member = member_service.get_member_by_id(booking.member_id)
                member_name = member.name if member else "未知"
                
                attendance_text = {
                    'pending': '未确认',
                    'present': '出席',
                    'absent': '缺席'
                }.get(booking.attendance_status, booking.attendance_status)
                
                print(f"  {i:<6} {member_name:<15} {attendance_text:<10}")
                attendance_list[i] = booking.member_id
            
            print(f"\n  请输入出席会员的序号（用逗号分隔，例如：1,3,5）")
            print(f"  输入 'all' 表示全部出席，输入 'none' 表示全部缺席")
            present_input = get_input("请输入")
            
            final_attendance = {}
            
            if present_input.lower() == 'all':
                for member_id in attendance_list.values():
                    final_attendance[member_id] = 'present'
            elif present_input.lower() == 'none':
                for member_id in attendance_list.values():
                    final_attendance[member_id] = 'absent'
            else:
                try:
                    present_indices = [int(idx.strip()) for idx in present_input.split(',')]
                    for i, member_id in attendance_list.items():
                        if i in present_indices:
                            final_attendance[member_id] = 'present'
                        else:
                            final_attendance[member_id] = 'absent'
                except ValueError as e:
                    print(f"\n  输入错误: {e}")
                    continue
            
            try:
                marked_count = class_service.mark_class_attendance(class_id, final_attendance)
                print(f"\n  批量标记完成！共标记 {marked_count} 人")
            except Exception as e:
                print(f"\n  批量标记考勤失败: {e}")
        
        elif choice == 12:
            print_header("查看课程统计")
            class_id = get_int_input("请输入课程ID", min_value=1)
            
            try:
                stats = class_service.get_class_statistics(class_id)
                
                print(f"\n  课程统计:")
                print(f"  课程ID: {stats['class_id']}")
                print(f"  课程名称: {stats['class_name']}")
                print(f"\n  预约情况:")
                print(f"  最大容量: {stats['max_participants']} 人")
                print(f"  当前预约: {stats['current_participants']} 人")
                print(f"  可用名额: {stats['available_spots']} 个")
                print(f"  是否满员: {'是' if stats['is_full'] else '否'}")
                print(f"\n  等待列表:")
                print(f"  等待列表启用: {'是' if stats['waitlist_enabled'] else '否'}")
                print(f"  等待列表人数: {stats['waitlist_count']} 人")
                print(f"\n  考勤情况:")
                print(f"  总预约人数: {stats['total_bookings']} 人")
                print(f"  出席人数: {stats['present_count']} 人")
                print(f"  缺席人数: {stats['absent_count']} 人")
                print(f"  未确认人数: {stats['pending_count']} 人")
                print(f"  出勤率: {stats['attendance_rate']}%")
            except Exception as e:
                print(f"\n  获取课程统计失败: {e}")
        
        elif choice == 13:
            print_header("查看教练课程统计")
            trainer_id = get_int_input("请输入教练ID", min_value=1)
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            try:
                stats = class_service.get_trainer_class_statistics(
                    trainer_id=trainer_id,
                    start_date=start_date,
                    end_date=end_date
                )
                
                print(f"\n  教练课程统计:")
                print(f"  教练ID: {stats['trainer_id']}")
                print(f"  教练姓名: {stats['trainer_name']}")
                print(f"\n  课程统计:")
                print(f"  总课程数: {stats['total_classes']} 节")
                print(f"  已排定: {stats['scheduled_classes']} 节")
                print(f"  已完成: {stats['completed_classes']} 节")
                print(f"  已取消: {stats['cancelled_classes']} 节")
                print(f"\n  参与情况:")
                print(f"  总参与人次: {stats['total_participants']} 人次")
                print(f"  总容量: {stats['total_capacity']} 人次")
                print(f"  平均占用率: {stats['avg_occupancy_rate']}%")
                print(f"\n  考勤情况:")
                print(f"  总预约人次: {stats['total_bookings']} 人次")
                print(f"  平均出勤率: {stats['attendance_rate']}%")
            except Exception as e:
                print(f"\n  获取教练统计失败: {e}")
        
        elif choice == 14:
            print_header("查看热门课程")
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            limit = get_int_input("显示排名数量", min_value=1, max_value=20, required=False) or 10
            
            try:
                popular_classes = class_service.get_popular_classes(
                    start_date=start_date,
                    end_date=end_date,
                    limit=limit
                )
                
                if not popular_classes:
                    print(f"\n  暂无课程数据。")
                else:
                    print(f"\n  热门课程类型排名 TOP {len(popular_classes)}:")
                    print(f"  {'排名':<6} {'课程类型':<20} {'课程数':<10} {'总参与人次':<12}")
                    print("  " + "-"*55)
                    for i, cls in enumerate(popular_classes, 1):
                        print(f"  {i:<6} {cls['class_type_name']:<20} {cls['class_count']:<10} {cls['total_participants']:<12}")
            except Exception as e:
                print(f"\n  获取热门课程失败: {e}")
        
        elif choice == 15:
            print_header("标记课程完成")
            class_id = get_int_input("请输入课程ID", min_value=1)
            
            try:
                result = class_service.complete_class(class_id)
                print(f"\n  课程已标记为完成！")
            except Exception as e:
                print(f"\n  标记课程完成失败: {e}")

def equipment_menu(db):
    equipment_service = EquipmentService(db)
    
    while True:
        print_header("器材管理")
        options = [
            "新增器材",
            "查看所有器材",
            "更新器材信息",
            "报修器材",
            "查看维修记录",
            "开始维修",
            "完成维修",
            "取消维修"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增器材")
            name = get_input("器材名称")
            type = get_input("器材类型 (可选)", required=False)
            brand = get_input("品牌 (可选)", required=False)
            model = get_input("型号 (可选)", required=False)
            purchase_date = get_date_input("购买日期 (可选)", required=False)
            purchase_price = get_float_input("购买价格 (可选)", min_value=0, required=False)
            location = get_input("存放位置 (可选)", required=False)
            description = get_input("描述 (可选)", required=False)
            
            try:
                equipment = equipment_service.create_equipment(
                    name=name,
                    type=type,
                    brand=brand,
                    model=model,
                    purchase_date=purchase_date,
                    purchase_price=purchase_price,
                    location=location,
                    description=description
                )
                print(f"\n  器材创建成功！器材ID: {equipment.id}, 名称: {equipment.name}")
            except Exception as e:
                print(f"\n  创建器材失败: {e}")
        
        elif choice == 2:
            print_header("所有器材列表")
            status_filter = get_input("按状态筛选 (可选: available/under_repair/out_of_service)", required=False)
            
            if status_filter:
                equipment_list = equipment_service.get_all_equipment(status=status_filter)
            else:
                equipment_list = equipment_service.get_all_equipment()
            
            if not equipment_list:
                print("  暂无器材数据。")
            else:
                print(f"\n  器材列表:")
                print(f"  {'ID':<5} {'名称':<20} {'类型':<15} {'品牌':<15} {'位置':<15} {'状态':<15}")
                print("  " + "-"*90)
                for equipment in equipment_list:
                    print(f"  {equipment.id:<5} {equipment.name:<20} {equipment.type or '-':<15} {equipment.brand or '-':<15} {equipment.location or '-':<15} {equipment.status:<15}")
        
        elif choice == 3:
            print_header("更新器材信息")
            equipment_id = get_int_input("请输入器材ID", min_value=1)
            equipment = equipment_service.get_equipment_by_id(equipment_id)
            
            if not equipment:
                print(f"\n  未找到ID为 {equipment_id} 的器材。")
                continue
            
            print(f"\n  当前信息:")
            print(f"  名称: {equipment.name}")
            print(f"  类型: {equipment.type or '-'}")
            print(f"  品牌: {equipment.brand or '-'}")
            print(f"  型号: {equipment.model or '-'}")
            print(f"  位置: {equipment.location or '-'}")
            print(f"  状态: {equipment.status}")
            
            print("\n  请输入新的信息（留空表示不修改）:")
            name = input("  名称: ").strip() or equipment.name
            type = input("  类型: ").strip()
            brand = input("  品牌: ").strip()
            model = input("  型号: ").strip()
            location = input("  位置: ").strip()
            status = input("  状态 (available/under_repair/out_of_service): ").strip()
            
            update_data = {}
            if name:
                update_data['name'] = name
            if type:
                update_data['type'] = type
            if brand:
                update_data['brand'] = brand
            if model:
                update_data['model'] = model
            if location:
                update_data['location'] = location
            if status:
                update_data['status'] = status
            
            try:
                updated_equipment = equipment_service.update_equipment(equipment_id, **update_data)
                print(f"\n  器材信息更新成功！")
            except Exception as e:
                print(f"\n  更新器材信息失败: {e}")
        
        elif choice == 4:
            print_header("报修器材")
            equipment_id = get_int_input("请输入器材ID", min_value=1)
            equipment = equipment_service.get_equipment_by_id(equipment_id)
            
            if not equipment:
                print(f"\n  未找到ID为 {equipment_id} 的器材。")
                continue
            
            description = get_input("故障描述")
            
            print("\n  严重程度:")
            print("  1. 轻微 (minor)")
            print("  2. 中等 (moderate)")
            print("  3. 严重 (major)")
            print("  4. 紧急 (critical)")
            
            severity_choice = get_int_input("请选择严重程度", 1, 4)
            severity_map = {1: 'minor', 2: 'moderate', 3: 'major', 4: 'critical'}
            severity = severity_map[severity_choice]
            
            reported_by = get_input("报修人 (可选)", required=False)
            estimated_cost = get_float_input("预估维修费用 (可选)", min_value=0, required=False)
            
            try:
                repair = equipment_service.report_repair(
                    equipment_id=equipment_id,
                    description=description,
                    severity=severity,
                    reported_by=reported_by,
                    estimated_cost=estimated_cost
                )
                severity_text = {
                    'minor': '轻微',
                    'moderate': '中等',
                    'major': '严重',
                    'critical': '紧急'
                }.get(severity, severity)
                
                print(f"\n  报修成功！")
                print(f"  维修ID: {repair.id}")
                print(f"  器材: {equipment.name}")
                print(f"  故障描述: {repair.description}")
                print(f"  严重程度: {severity_text}")
                print(f"  预估费用: {repair.estimated_cost or '未指定'}元")
            except Exception as e:
                print(f"\n  报修失败: {e}")
        
        elif choice == 5:
            print_header("查看维修记录")
            equipment_id = get_int_input("按器材ID筛选 (可选，输入0查看所有)", min_value=0, required=False)
            status_filter = get_input("按状态筛选 (可选: reported/in_progress/completed/cancelled)", required=False)
            
            if equipment_id and equipment_id > 0:
                equipment = equipment_service.get_equipment_by_id(equipment_id)
                if not equipment:
                    print(f"\n  未找到ID为 {equipment_id} 的器材。")
                    continue
                
                if status_filter:
                    repairs = equipment_service.get_all_repairs(status=status_filter, equipment_id=equipment_id)
                else:
                    repairs = equipment_service.get_all_repairs(equipment_id=equipment_id)
            else:
                if status_filter:
                    repairs = equipment_service.get_all_repairs(status=status_filter)
                else:
                    repairs = equipment_service.get_all_repairs()
            
            if not repairs:
                print("  暂无维修记录。")
            else:
                print(f"\n  维修记录列表:")
                print(f"  {'ID':<5} {'器材':<20} {'报修日期':<20} {'严重程度':<10} {'状态':<15} {'预估费用':<10}")
                print("  " + "-"*95)
                for repair in repairs:
                    equipment = equipment_service.get_equipment_by_id(repair.equipment_id)
                    equipment_name = equipment.name if equipment else "未知"
                    report_date = repair.report_date.strftime("%Y-%m-%d %H:%M") if repair.report_date else ""
                    severity_text = {
                        'minor': '轻微',
                        'moderate': '中等',
                        'major': '严重',
                        'critical': '紧急'
                    }.get(repair.severity, repair.severity)
                    estimated_cost = f"{repair.estimated_cost}元" if repair.estimated_cost else "-"
                    print(f"  {repair.id:<5} {equipment_name:<20} {report_date:<20} {severity_text:<10} {repair.status:<15} {estimated_cost:<10}")
        
        elif choice == 6:
            print_header("开始维修")
            repair_id = get_int_input("请输入维修记录ID", min_value=1)
            repair = equipment_service.get_repair_by_id(repair_id)
            
            if not repair:
                print(f"\n  未找到ID为 {repair_id} 的维修记录。")
                continue
            
            actual_cost = get_float_input("实际维修费用 (可选)", min_value=0, required=False)
            notes = get_input("备注 (可选)", required=False)
            
            try:
                repair = equipment_service.start_repair(
                    repair_id=repair_id,
                    actual_cost=actual_cost,
                    notes=notes
                )
                print(f"\n  维修已开始！")
            except Exception as e:
                print(f"\n  开始维修失败: {e}")
        
        elif choice == 7:
            print_header("完成维修")
            repair_id = get_int_input("请输入维修记录ID", min_value=1)
            repair = equipment_service.get_repair_by_id(repair_id)
            
            if not repair:
                print(f"\n  未找到ID为 {repair_id} 的维修记录。")
                continue
            
            actual_cost = get_float_input("实际维修费用 (可选)", min_value=0, required=False)
            notes = get_input("备注 (可选)", required=False)
            
            try:
                repair = equipment_service.complete_repair(
                    repair_id=repair_id,
                    actual_cost=actual_cost,
                    notes=notes
                )
                print(f"\n  维修已完成！器材状态已恢复为可用。")
            except Exception as e:
                print(f"\n  完成维修失败: {e}")
        
        elif choice == 8:
            print_header("取消维修")
            repair_id = get_int_input("请输入维修记录ID", min_value=1)
            notes = get_input("取消原因 (可选)", required=False)
            
            try:
                repair = equipment_service.cancel_repair(repair_id, notes)
                print(f"\n  维修已取消！器材状态已恢复为可用。")
            except Exception as e:
                print(f"\n  取消维修失败: {e}")

def attendance_menu(db):
    attendance_service = AttendanceService(db)
    member_service = MemberService(db)
    
    while True:
        print_header("考勤打卡")
        options = [
            "会员签到",
            "会员签退",
            "查看当前在场会员",
            "查看会员考勤记录",
            "查看所有考勤记录",
            "查看考勤统计"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("会员签到")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            location = get_input("签到地点 (可选)", required=False)
            notes = get_input("备注 (可选)", required=False)
            
            try:
                attendance = attendance_service.check_in(
                    member_id=member_id,
                    location=location,
                    notes=notes
                )
                print(f"\n  签到成功！")
                print(f"  会员: {member.name}")
                print(f"  签到时间: {attendance.check_in_time.strftime('%Y-%m-%d %H:%M:%S')}")
                if location:
                    print(f"  签到地点: {location}")
            except Exception as e:
                print(f"\n  签到失败: {e}")
        
        elif choice == 2:
            print_header("会员签退")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            notes = get_input("备注 (可选)", required=False)
            
            try:
                attendance = attendance_service.check_out(
                    member_id=member_id,
                    notes=notes
                )
                print(f"\n  签退成功！")
                print(f"  会员: {member.name}")
                print(f"  签到时间: {attendance.check_in_time.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"  签退时间: {attendance.check_out_time.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"  停留时长: {attendance.duration}分钟")
            except Exception as e:
                print(f"\n  签退失败: {e}")
        
        elif choice == 3:
            print_header("当前在场会员")
            active_attendances = attendance_service.get_active_check_ins()
            
            if not active_attendances:
                print("  当前没有在场会员。")
            else:
                print(f"\n  在场会员列表:")
                print(f"  {'会员ID':<10} {'姓名':<15} {'手机号':<15} {'签到时间':<20} {'签到地点':<15}")
                print("  " + "-"*85)
                for attendance in active_attendances:
                    member = member_service.get_member_by_id(attendance.member_id)
                    member_name = member.name if member else "未知"
                    member_phone = member.phone if member else "-"
                    check_in_time = attendance.check_in_time.strftime("%Y-%m-%d %H:%M:%S") if attendance.check_in_time else ""
                    print(f"  {attendance.member_id:<10} {member_name:<15} {member_phone:<15} {check_in_time:<20} {attendance.location or '-':<15}")
        
        elif choice == 4:
            print_header("查看会员考勤记录")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            attendances = attendance_service.get_member_attendance(
                member_id=member_id,
                start_date=start_date,
                end_date=end_date
            )
            
            if not attendances:
                print(f"\n  会员 {member.name} 暂无考勤记录。")
            else:
                print(f"\n  会员 {member.name} 的考勤记录:")
                print(f"  {'ID':<5} {'签到时间':<20} {'签退时间':<20} {'时长(分钟)':<12} {'地点':<15}")
                print("  " + "-"*85)
                for attendance in attendances:
                    check_in_time = attendance.check_in_time.strftime("%Y-%m-%d %H:%M") if attendance.check_in_time else "-"
                    check_out_time = attendance.check_out_time.strftime("%Y-%m-%d %H:%M") if attendance.check_out_time else "-"
                    duration = attendance.duration or "-"
                    print(f"  {attendance.id:<5} {check_in_time:<20} {check_out_time:<20} {duration:<12} {attendance.location or '-':<15}")
        
        elif choice == 5:
            print_header("查看所有考勤记录")
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            attendances = attendance_service.get_all_attendance(
                start_date=start_date,
                end_date=end_date
            )
            
            if not attendances:
                print("  暂无考勤记录。")
            else:
                print(f"\n  考勤记录列表:")
                print(f"  {'ID':<5} {'会员':<15} {'签到时间':<20} {'签退时间':<20} {'时长(分钟)':<12}")
                print("  " + "-"*80)
                for attendance in attendances:
                    member = member_service.get_member_by_id(attendance.member_id)
                    member_name = member.name if member else "未知"
                    check_in_time = attendance.check_in_time.strftime("%Y-%m-%d %H:%M") if attendance.check_in_time else "-"
                    check_out_time = attendance.check_out_time.strftime("%Y-%m-%d %H:%M") if attendance.check_out_time else "-"
                    duration = attendance.duration or "-"
                    print(f"  {attendance.id:<5} {member_name:<15} {check_in_time:<20} {check_out_time:<20} {duration:<12}")
        
        elif choice == 6:
            print_header("查看考勤统计")
            member_id = get_int_input("按会员ID统计 (可选，输入0统计所有)", min_value=0, required=False)
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            stats = attendance_service.get_attendance_statistics(
                member_id=member_id if member_id and member_id > 0 else None,
                start_date=start_date,
                end_date=end_date
            )
            
            print(f"\n  考勤统计结果:")
            print(f"  总打卡次数: {stats['total_check_ins']}")
            print(f"  已完成打卡: {stats['completed_check_ins']}")
            print(f"  进行中打卡: {stats['active_check_ins']}")
            print(f"  总停留时长: {stats['total_duration_minutes']}分钟")
            if stats['average_duration_minutes'] > 0:
                print(f"  平均停留时长: {stats['average_duration_minutes']:.1f}分钟")

def consumption_menu(db):
    consumption_service = ConsumptionService(db)
    member_service = MemberService(db)
    
    while True:
        print_header("消费记录")
        options = [
            "新增消费记录",
            "查看会员消费记录",
            "查看所有消费记录",
            "查看消费统计",
            "查看消费排名"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增消费记录")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            print("\n  消费类型:")
            print("  1. 会员卡 (membership)")
            print("  2. 私教课程 (private_lesson)")
            print("  3. 课程预约 (class_booking)")
            print("  4. 产品购买 (product)")
            print("  5. 服务消费 (service)")
            print("  6. 其他 (other)")
            
            type_choice = get_int_input("请选择消费类型", 1, 6)
            type_map = {
                1: 'membership',
                2: 'private_lesson',
                3: 'class_booking',
                4: 'product',
                5: 'service',
                6: 'other'
            }
            consumption_type = type_map[type_choice]
            
            description = get_input("消费描述")
            amount = get_float_input("消费金额", min_value=0)
            
            print("\n  支付方式:")
            print("  1. 现金")
            print("  2. 微信支付")
            print("  3. 支付宝")
            print("  4. 银行卡")
            print("  5. 会员卡")
            print("  6. 其他")
            
            payment_choice = get_int_input("请选择支付方式 (可选，输入0跳过)", 0, 6, required=False)
            payment_map = {
                1: 'cash',
                2: 'wechat',
                3: 'alipay',
                4: 'bank_card',
                5: 'membership_card',
                6: 'other'
            }
            payment_method = payment_map.get(payment_choice) if payment_choice else None
            
            notes = get_input("备注 (可选)", required=False)
            
            try:
                consumption = consumption_service.create_consumption(
                    member_id=member_id,
                    consumption_type=consumption_type,
                    description=description,
                    amount=amount,
                    payment_method=payment_method,
                    notes=notes
                )
                type_text = {
                    'membership': '会员卡',
                    'private_lesson': '私教课程',
                    'class_booking': '课程预约',
                    'product': '产品购买',
                    'service': '服务消费',
                    'other': '其他'
                }.get(consumption_type, consumption_type)
                
                print(f"\n  消费记录创建成功！")
                print(f"  消费ID: {consumption.id}")
                print(f"  会员: {member.name}")
                print(f"  消费类型: {type_text}")
                print(f"  描述: {consumption.description}")
                print(f"  金额: {consumption.amount}元")
                print(f"  交易时间: {consumption.transaction_date.strftime('%Y-%m-%d %H:%M:%S')}")
            except Exception as e:
                print(f"\n  创建消费记录失败: {e}")
        
        elif choice == 2:
            print_header("查看会员消费记录")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            consumptions = consumption_service.get_member_consumptions(
                member_id=member_id,
                start_date=start_date,
                end_date=end_date
            )
            
            if not consumptions:
                print(f"\n  会员 {member.name} 暂无消费记录。")
            else:
                print(f"\n  会员 {member.name} 的消费记录:")
                print(f"  {'ID':<5} {'类型':<15} {'描述':<25} {'金额':<10} {'时间':<20}")
                print("  " + "-"*85)
                for consumption in consumptions:
                    type_text = {
                        'membership': '会员卡',
                        'private_lesson': '私教课程',
                        'class_booking': '课程预约',
                        'product': '产品购买',
                        'service': '服务消费',
                        'other': '其他'
                    }.get(consumption.consumption_type, consumption.consumption_type)
                    transaction_time = consumption.transaction_date.strftime("%Y-%m-%d %H:%M") if consumption.transaction_date else ""
                    description = consumption.description[:22] + "..." if len(consumption.description) > 25 else consumption.description
                    print(f"  {consumption.id:<5} {type_text:<15} {description:<25} {consumption.amount:<10} {transaction_time:<20}")
        
        elif choice == 3:
            print_header("查看所有消费记录")
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            consumptions = consumption_service.get_all_consumptions(
                start_date=start_date,
                end_date=end_date
            )
            
            if not consumptions:
                print("  暂无消费记录。")
            else:
                print(f"\n  消费记录列表:")
                print(f"  {'ID':<5} {'会员':<15} {'类型':<15} {'金额':<10} {'时间':<20}")
                print("  " + "-"*75)
                for consumption in consumptions:
                    member = member_service.get_member_by_id(consumption.member_id)
                    member_name = member.name if member else "未知"
                    type_text = {
                        'membership': '会员卡',
                        'private_lesson': '私教课程',
                        'class_booking': '课程预约',
                        'product': '产品购买',
                        'service': '服务消费',
                        'other': '其他'
                    }.get(consumption.consumption_type, consumption.consumption_type)
                    transaction_time = consumption.transaction_date.strftime("%Y-%m-%d %H:%M") if consumption.transaction_date else ""
                    print(f"  {consumption.id:<5} {member_name:<15} {type_text:<15} {consumption.amount:<10} {transaction_time:<20}")
        
        elif choice == 4:
            print_header("查看消费统计")
            member_id = get_int_input("按会员ID统计 (可选，输入0统计所有)", min_value=0, required=False)
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            stats = consumption_service.get_consumption_statistics(
                member_id=member_id if member_id and member_id > 0 else None,
                start_date=start_date,
                end_date=end_date
            )
            
            print(f"\n  消费统计结果:")
            print(f"  总消费次数: {stats['total_count']}")
            print(f"  总消费金额: {stats['total_amount']}元")
            if stats['average_amount'] > 0:
                print(f"  平均消费金额: {stats['average_amount']:.2f}元")
            
            if stats['type_summary']:
                print(f"\n  按类型统计:")
                for c_type, type_stats in stats['type_summary'].items():
                    type_text = {
                        'membership': '会员卡',
                        'private_lesson': '私教课程',
                        'class_booking': '课程预约',
                        'product': '产品购买',
                        'service': '服务消费',
                        'other': '其他'
                    }.get(c_type, c_type)
                    print(f"  - {type_text}: {type_stats['count']}次, 共 {type_stats['total_amount']}元")
        
        elif choice == 5:
            print_header("查看消费排名")
            limit = get_int_input("显示排名数量", min_value=1, max_value=100, required=False) or 10
            start_date = get_date_input("开始日期 (可选)", required=False)
            end_date = get_date_input("结束日期 (可选)", required=False)
            
            top_spenders = consumption_service.get_top_spenders(
                limit=limit,
                start_date=start_date,
                end_date=end_date
            )
            
            if not top_spenders:
                print("  暂无消费数据。")
            else:
                print(f"\n  消费排名 TOP {len(top_spenders)}:")
                print(f"  {'排名':<5} {'会员':<15} {'消费次数':<10} {'总消费金额':<15}")
                print("  " + "-"*55)
                for i, spender in enumerate(top_spenders, 1):
                    member_name = spender['member'].name if spender['member'] else "未知"
                    print(f"  {i:<5} {member_name:<15} {spender['purchase_count']:<10} {spender['total_spent']:<15}元")

def reminder_menu(db):
    reminder_service = ReminderService(db)
    member_service = MemberService(db)
    
    while True:
        print_header("到期提醒")
        options = [
            "新增提醒",
            "查看即将到期提醒",
            "查看所有提醒",
            "生成会员卡到期提醒",
            "生成生日提醒",
            "检查并发送提醒",
            "标记提醒已发送",
            "取消提醒"
        ]
        print_menu(options)
        
        choice = get_int_input("请选择操作", 0, len(options))
        
        if choice == 0:
            break
        
        elif choice == 1:
            print_header("新增提醒")
            member_id = get_int_input("请输入会员ID", min_value=1)
            member = member_service.get_member_by_id(member_id)
            
            if not member:
                print(f"\n  未找到ID为 {member_id} 的会员。")
                continue
            
            print("\n  提醒类型:")
            print("  1. 会员卡到期 (membership_expiry)")
            print("  2. 课程提醒 (class_reminder)")
            print("  3. 私教课程提醒 (private_lesson_reminder)")
            print("  4. 生日提醒 (birthday_reminder)")
            print("  5. 其他 (other)")
            
            type_choice = get_int_input("请选择提醒类型", 1, 5)
            type_map = {
                1: 'membership_expiry',
                2: 'class_reminder',
                3: 'private_lesson_reminder',
                4: 'birthday_reminder',
                5: 'other'
            }
            reminder_type = type_map[type_choice]
            
            reminder_date = get_date_input("提醒日期")
            description = get_input("提醒内容 (可选)", required=False)
            
            try:
                reminder = reminder_service.create_reminder(
                    member_id=member_id,
                    reminder_type=reminder_type,
                    reminder_date=reminder_date,
                    description=description
                )
                type_text = {
                    'membership_expiry': '会员卡到期',
                    'class_reminder': '课程提醒',
                    'private_lesson_reminder': '私教课程提醒',
                    'birthday_reminder': '生日提醒',
                    'other': '其他'
                }.get(reminder_type, reminder_type)
                
                print(f"\n  提醒创建成功！")
                print(f"  提醒ID: {reminder.id}")
                print(f"  会员: {member.name}")
                print(f"  类型: {type_text}")
                print(f"  提醒日期: {reminder.reminder_date.strftime('%Y-%m-%d')}")
                if reminder.description:
                    print(f"  内容: {reminder.description}")
            except Exception as e:
                print(f"\n  创建提醒失败: {e}")
        
        elif choice == 2:
            print_header("查看即将到期提醒")
            days = get_int_input("查看未来多少天内的提醒", min_value=1, max_value=365, required=False) or 7
            
            reminders = reminder_service.get_upcoming_reminders(days=days)
            
            if not reminders:
                print(f"  未来 {days} 天内暂无提醒。")
            else:
                print(f"\n  未来 {days} 天内的提醒:")
                print(f"  {'ID':<5} {'会员':<15} {'类型':<15} {'提醒日期':<15} {'状态':<10}")
                print("  " + "-"*70)
                for reminder in reminders:
                    member = member_service.get_member_by_id(reminder.member_id)
                    member_name = member.name if member else "未知"
                    type_text = {
                        'membership_expiry': '会员卡到期',
                        'class_reminder': '课程提醒',
                        'private_lesson_reminder': '私教课程提醒',
                        'birthday_reminder': '生日提醒',
                        'other': '其他'
                    }.get(reminder.reminder_type, reminder.reminder_type)
                    reminder_date = reminder.reminder_date.strftime("%Y-%m-%d") if reminder.reminder_date else ""
                    print(f"  {reminder.id:<5} {member_name:<15} {type_text:<15} {reminder_date:<15} {reminder.status:<10}")
        
        elif choice == 3:
            print_header("查看所有提醒")
            status_filter = get_input("按状态筛选 (可选: pending/sent/cancelled)", required=False)
            
            if status_filter:
                reminders = reminder_service.get_all_reminders(status=status_filter)
            else:
                reminders = reminder_service.get_all_reminders()
            
            if not reminders:
                print("  暂无提醒记录。")
            else:
                print(f"\n  提醒列表:")
                print(f"  {'ID':<5} {'会员':<15} {'类型':<15} {'提醒日期':<15} {'状态':<10} {'发送时间':<20}")
                print("  " + "-"*90)
                for reminder in reminders:
                    member = member_service.get_member_by_id(reminder.member_id)
                    member_name = member.name if member else "未知"
                    type_text = {
                        'membership_expiry': '会员卡到期',
                        'class_reminder': '课程提醒',
                        'private_lesson_reminder': '私教课程提醒',
                        'birthday_reminder': '生日提醒',
                        'other': '其他'
                    }.get(reminder.reminder_type, reminder.reminder_type)
                    reminder_date = reminder.reminder_date.strftime("%Y-%m-%d") if reminder.reminder_date else ""
                    sent_time = reminder.sent_at.strftime("%Y-%m-%d %H:%M") if reminder.sent_at else "-"
                    print(f"  {reminder.id:<5} {member_name:<15} {type_text:<15} {reminder_date:<15} {reminder.status:<10} {sent_time:<20}")
        
        elif choice == 4:
            print_header("生成会员卡到期提醒")
            days = get_int_input("提前多少天提醒", min_value=1, max_value=30, required=False) or 7
            
            try:
                reminders = reminder_service.generate_membership_expiry_reminders(days=days)
                print(f"\n  成功生成 {len(reminders)} 条会员卡到期提醒。")
                for reminder in reminders:
                    member = member_service.get_member_by_id(reminder.member_id)
                    member_name = member.name if member else "未知"
                    print(f"  - 会员: {member_name}, 提醒日期: {reminder.reminder_date.strftime('%Y-%m-%d')}")
            except Exception as e:
                print(f"\n  生成提醒失败: {e}")
        
        elif choice == 5:
            print_header("生成生日提醒")
            days = get_int_input("提前多少天提醒", min_value=1, max_value=30, required=False) or 7
            
            try:
                reminders = reminder_service.generate_birthday_reminders(days=days)
                print(f"\n  成功生成 {len(reminders)} 条生日提醒。")
                for reminder in reminders:
                    member = member_service.get_member_by_id(reminder.member_id)
                    member_name = member.name if member else "未知"
                    print(f"  - 会员: {member_name}, 提醒日期: {reminder.reminder_date.strftime('%Y-%m-%d')}")
            except Exception as e:
                print(f"\n  生成提醒失败: {e}")
        
        elif choice == 6:
            print_header("检查并发送提醒")
            
            try:
                sent_reminders = reminder_service.check_and_send_reminders()
                print(f"\n  成功发送 {len(sent_reminders)} 条提醒。")
                for reminder in sent_reminders:
                    member = member_service.get_member_by_id(reminder.member_id)
                    member_name = member.name if member else "未知"
                    type_text = {
                        'membership_expiry': '会员卡到期',
                        'class_reminder': '课程提醒',
                        'private_lesson_reminder': '私教课程提醒',
                        'birthday_reminder': '生日提醒',
                        'other': '其他'
                    }.get(reminder.reminder_type, reminder.reminder_type)
                    print(f"  - 会员: {member_name}, 类型: {type_text}")
            except Exception as e:
                print(f"\n  发送提醒失败: {e}")
        
        elif choice == 7:
            print_header("标记提醒已发送")
            reminder_id = get_int_input("请输入提醒ID", min_value=1)
            
            try:
                reminder = reminder_service.mark_as_sent(reminder_id)
                print(f"\n  提醒已标记为已发送！")
            except Exception as e:
                print(f"\n  标记提醒失败: {e}")
        
        elif choice == 8:
            print_header("取消提醒")
            reminder_id = get_int_input("请输入提醒ID", min_value=1)
            
            try:
                reminder = reminder_service.cancel_reminder(reminder_id)
                print(f"\n  提醒已取消！")
            except Exception as e:
                print(f"\n  取消提醒失败: {e}")

def main_menu():
    print_header("健身房管理系统")
    print("\n  欢迎使用健身房管理系统！")
    print("\n  请选择功能模块:")
    print("  1. 会员管理")
    print("  2. 私教管理")
    print("  3. 团体课程管理")
    print("  4. 器材管理")
    print("  5. 考勤打卡")
    print("  6. 消费记录")
    print("  7. 到期提醒")
    print("  0. 退出系统")
    print("="*60)

def main():
    init_db()
    
    db = SessionLocal()
    
    try:
        while True:
            main_menu()
            choice = get_int_input("\n  请选择操作", 0, 7)
            
            if choice == 0:
                print("\n  感谢使用健身房管理系统，再见！")
                break
            
            elif choice == 1:
                member_menu(db)
            
            elif choice == 2:
                trainer_menu(db)
            
            elif choice == 3:
                class_menu(db)
            
            elif choice == 4:
                equipment_menu(db)
            
            elif choice == 5:
                attendance_menu(db)
            
            elif choice == 6:
                consumption_menu(db)
            
            elif choice == 7:
                reminder_menu(db)
    
    except KeyboardInterrupt:
        print("\n\n  程序已中断，再见！")
    
    finally:
        db.close()

if __name__ == "__main__":
    main()
