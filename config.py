import os

class BaseConfig(object):
    DEBUG = False
    SECRET_KEY = '\xeflR\xdf\xf8^mb&T\x96W\x81\xd5\x9c4\x94\n\x97p\x7f\xc0\xbc\x03'
    SQLALCHEMY_DATABASE_URI = os.environ['DATABASE_URL']

class DevelopmentConfig(BaseConfig):
    DEBUG = True

class ProductionConfig(BaseConfig):
    DEBUG = False