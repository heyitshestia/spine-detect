try:
    import mmengine
    from mmengine.logging import LogProcessor
    print('LogProcessor OK:', LogProcessor)
except Exception as e:
    print('LogProcessor import error:', repr(e))

try:
    from mmengine.visualization import TensorboardVisBackend
    print('TensorboardVisBackend OK:', TensorboardVisBackend)
except Exception as e:
    print('TensorboardVisBackend import error:', repr(e))

