import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'gym.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'gym-management-system-secret-key'
    
    # 会员卡类型配置
    MEMBERSHIP_TYPES = {
        'monthly': {
            'name': '月卡',
            'duration_days': 30,
            'price': 299,
            'description': '30天有效期，可使用所有设施'
        },
        'quarterly': {
            'name': '季卡',
            'duration_days': 90,
            'price': 799,
            'description': '90天有效期，可使用所有设施'
        },
        'yearly': {
            'name': '年卡',
            'duration_days': 365,
            'price': 2999,
            'description': '365天有效期，可使用所有设施，赠送私人教练课程2次'
        },
        'private_training': {
            'name': '私教课程',
            'duration_days': 365,
            'price': 200,
            'description': '单次私教课程，1小时'
        }
    }
    
    # 私教等级配置
    TRAINER_LEVELS = {
        'junior': {
            'name': '初级教练',
            'hourly_rate': 150,
            'description': '工作经验1-3年'
        },
        'intermediate': {
            'name': '中级教练',
            'hourly_rate': 200,
            'description': '工作经验3-5年'
        },
        'senior': {
            'name': '高级教练',
            'hourly_rate': 300,
            'description': '工作经验5年以上'
        }
    }
    
    # 课程类型配置
    CLASS_TYPES = {
        'yoga': {
            'name': '瑜伽',
            'description': '通过体式和呼吸法锻炼身体和心灵',
            'default_duration': 60,
            'default_max_participants': 20
        },
        'spinning': {
            'name': '动感单车',
            'description': '高强度有氧训练，燃烧卡路里',
            'default_duration': 45,
            'default_max_participants': 25
        },
        'strength': {
            'name': '力量训练',
            'description': '增强肌肉力量和耐力',
            'default_duration': 60,
            'default_max_participants': 15
        },
        'aerobics': {
            'name': '有氧操',
            'description': '节奏感强的全身性有氧运动',
            'default_duration': 60,
            'default_max_participants': 30
        },
        'pilates': {
            'name': '普拉提',
            'description': '核心力量训练和身体控制',
            'default_duration': 50,
            'default_max_participants': 15
        },
        'boxing': {
            'name': '搏击操',
            'description': '结合拳击动作的高强度训练',
            'default_duration': 45,
            'default_max_participants': 20
        },
        'dance': {
            'name': '舞蹈课',
            'description': '各种风格的舞蹈健身',
            'default_duration': 60,
            'default_max_participants': 25
        },
        'hiit': {
            'name': 'HIIT高强度间歇',
            'description': '短时间高强度与休息交替的训练',
            'default_duration': 30,
            'default_max_participants': 20
        },
        'stretching': {
            'name': '拉伸放松',
            'description': '肌肉拉伸和放松训练',
            'default_duration': 30,
            'default_max_participants': 20
        },
        'functional': {
            'name': '功能性训练',
            'description': '提高日常活动能力的综合训练',
            'default_duration': 60,
            'default_max_participants': 15
        }
    }
    
    # 课程难度级别配置
    CLASS_LEVELS = {
        'beginner': {
            'name': '初级',
            'description': '适合新手，动作简单易学'
        },
        'intermediate': {
            'name': '中级',
            'description': '适合有一定基础的学员'
        },
        'advanced': {
            'name': '高级',
            'description': '适合经验丰富的学员，高强度训练'
        },
        'all_levels': {
            'name': '所有级别',
            'description': '适合所有级别的学员'
        }
    }
    
    # 预约取消时间限制（分钟）
    BOOKING_CANCELLATION_LIMIT = 24 * 60  # 开课前24小时内不能取消
    
    # 课程提醒提前时间（分钟）
    CLASS_REMINDER_MINUTES = 60  # 开课前60分钟提醒
