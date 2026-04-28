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
