from mmengine.config import Config
from mmengine.registry import LOG_PROCESSORS

cfg = Config.fromfile('configs/spinexr_sparse_rcnn.py')
print('custom_imports in cfg:', 'custom_imports' in cfg)
print('LOG_PROCESSORS locations after load:', LOG_PROCESSORS._locations)
try:
    cls = LOG_PROCESSORS.get('LogProcessor')
    print('LogProcessor resolved:', cls)
except Exception as e:
    print('LogProcessor resolve error:', e)

