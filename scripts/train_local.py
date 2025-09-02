from mmengine.config import Config
from mmengine.runner import Runner


def main():
    cfg = Config.fromfile('configs/spinexr_sparse_rcnn.py')
    cfg.work_dir = cfg.get('work_dir', 'runs/debug_local')
    runner = Runner.from_cfg(cfg)
    runner.train()


if __name__ == '__main__':
    main()

