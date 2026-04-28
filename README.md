# 健身房管理系统

基于 Python 开发的健身房管理系统，完整实现会员办卡、课程预约、私教管理、器材报修、考勤打卡、到期提醒、消费记录等核心功能，全流程线上化闭环管理。

## 功能特性

### 1. 会员管理
- 会员注册与信息管理
- 会员卡购买（月卡、季卡、年卡、私教课程）
- 会员有效期检查
- 会员信息查询与更新

### 2. 私教管理
- 教练信息管理
- 教练等级配置（初级、中级、高级）
- 私教课程预约
- 教练时间可用性检查
- 课程考勤管理

### 3. 团体课程管理
- 课程创建与管理
- 课程预约系统
- 参与人数限制
- 课程状态管理
- 预约考勤管理

### 4. 器材管理
- 器材信息管理
- 器材报修系统
- 维修状态跟踪
- 维修费用记录

### 5. 考勤打卡
- 会员签到/签退
- 实时在场会员查看
- 考勤记录查询
- 考勤统计分析

### 6. 消费记录
- 消费记录管理
- 多种支付方式支持
- 消费统计分析
- 消费排名统计
- 按类型统计消费

### 7. 到期提醒
- 会员卡到期提醒
- 生日提醒
- 课程提醒
- 自定义提醒
- 提醒状态管理

## 项目结构

```
42804/
├── config.py              # 配置文件（会员卡类型、教练等级等）
├── database.py            # 数据库连接与初始化
├── main.py                # 主程序入口（命令行界面）
├── test_system.py         # 系统测试脚本
├── requirements.txt       # 依赖包列表
├── models/                # 数据模型
│   ├── __init__.py
│   └── models.py          # 所有数据库模型定义
├── services/              # 业务逻辑服务
│   ├── __init__.py
│   ├── member_service.py       # 会员管理服务
│   ├── trainer_service.py      # 私教管理服务
│   ├── class_service.py        # 团体课程服务
│   ├── equipment_service.py    # 器材管理服务
│   ├── attendance_service.py   # 考勤打卡服务
│   ├── consumption_service.py  # 消费记录服务
│   └── reminder_service.py     # 到期提醒服务
└── utils/                 # 工具函数
    └── __init__.py
```

## 技术栈

- **Python 3.9+**
- **SQLAlchemy 2.0+** - ORM 框架
- **SQLite** - 数据库（可替换为 MySQL/PostgreSQL）
- **python-dateutil** - 日期处理

## 安装与运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

或者使用用户模式安装：

```bash
pip install --user -r requirements.txt
```

### 2. 初始化数据库

首次运行时会自动初始化数据库：

```bash
python main.py
```

### 3. 运行系统

```bash
python main.py
```

### 4. 运行测试

```bash
python test_system.py
```

## 使用说明

### 主菜单

运行 `python main.py` 后，会显示主菜单：

```
============================================================
  健身房管理系统
============================================================

  欢迎使用健身房管理系统！

  请选择功能模块:
  1. 会员管理
  2. 私教管理
  3. 团体课程管理
  4. 器材管理
  5. 考勤打卡
  6. 消费记录
  7. 到期提醒
  0. 退出系统
============================================================
```

### 会员卡类型

系统支持以下会员卡类型（可在 `config.py` 中配置）：

| 类型 | 名称 | 价格 | 有效期 | 描述 |
|------|------|------|--------|------|
| monthly | 月卡 | 299元 | 30天 | 30天有效期，可使用所有设施 |
| quarterly | 季卡 | 799元 | 90天 | 90天有效期，可使用所有设施 |
| yearly | 年卡 | 2999元 | 365天 | 365天有效期，赠送私人教练课程2次 |
| private_training | 私教课程 | 200元 | 365天 | 单次私教课程，1小时 |

### 教练等级

系统支持以下教练等级（可在 `config.py` 中配置）：

| 等级 | 名称 | 时薪 | 描述 |
|------|------|------|------|
| junior | 初级教练 | 150元/小时 | 工作经验1-3年 |
| intermediate | 中级教练 | 200元/小时 | 工作经验3-5年 |
| senior | 高级教练 | 300元/小时 | 工作经验5年以上 |

## 数据库模型

### 主要数据表

1. **members** - 会员表
2. **memberships** - 会员卡表
3. **trainers** - 教练表
4. **classes** - 团体课程表
5. **class_bookings** - 课程预约表
6. **private_lesson_bookings** - 私教课程预约表
7. **equipment** - 器材表
8. **equipment_repairs** - 器材维修记录表
9. **attendance** - 考勤记录表
10. **consumption_records** - 消费记录表
11. **reminders** - 提醒表

## 配置说明

### 修改数据库连接

在 `config.py` 中修改 `SQLALCHEMY_DATABASE_URI`：

```python
# SQLite (默认)
SQLALCHEMY_DATABASE_URI = 'sqlite:///gym.db'

# MySQL
# SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost/gym'

# PostgreSQL
# SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@localhost/gym'
```

### 自定义会员卡类型

在 `config.py` 的 `MEMBERSHIP_TYPES` 中添加或修改：

```python
MEMBERSHIP_TYPES = {
    'new_type': {
        'name': '新卡类型',
        'duration_days': 180,
        'price': 1499,
        'description': '半年卡，180天有效期'
    }
}
```

## 扩展功能

### 添加新的支付方式

在 `consumption_service.py` 中扩展支付方式映射：

```python
payment_map = {
    1: 'cash',
    2: 'wechat',
    3: 'alipay',
    4: 'bank_card',
    5: 'membership_card',
    6: 'other',
    # 添加新支付方式
    7: 'credit_card'
}
```

### 添加新的提醒类型

在 `reminder_service.py` 中扩展提醒类型：

```python
valid_types = [
    'membership_expiry',
    'class_reminder',
    'private_lesson_reminder',
    'birthday_reminder',
    'other',
    # 添加新提醒类型
    'payment_reminder'
]
```

## 常见问题

### Q: 如何修改数据库位置？

A: 在 `config.py` 中修改 `SQLALCHEMY_DATABASE_URI` 的路径。

### Q: 如何添加新的会员卡类型？

A: 在 `config.py` 的 `MEMBERSHIP_TYPES` 字典中添加新类型。

### Q: 如何修改教练等级和时薪？

A: 在 `config.py` 的 `TRAINER_LEVELS` 字典中修改配置。

### Q: 系统支持多门店吗？

A: 当前版本支持单门店。如需多门店支持，可以在各个模型中添加 `store_id` 字段，并在查询时进行过滤。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件

---

**注意**: 这是一个演示版本，生产环境使用前建议：
1. 使用更安全的数据库（MySQL/PostgreSQL）
2. 添加用户认证和权限管理
3. 添加数据备份机制
4. 添加日志记录
5. 进行安全审计
