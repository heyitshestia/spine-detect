_base_ = 'mmdet::sparse_rcnn/sparse-rcnn_r50_fpn_1x_coco.py'

# Preload modules so registries have required classes (LogProcessor, VisBackends)
custom_imports = dict(
    imports=[
        'mmengine.runner.log_processor',
        'mmengine.visualization.vis_backend',
    ],
    allow_failed_imports=False,
)

# Class list inline to avoid import path issues
CLASSES = (
    "Ankylosis",
    "Disc space narrowing",
    "Enthesophytes",
    "Foraminal stenosis",
    "Fracture",
    "Osteophytes",
    "Sclerotic lesion",
    "Spondylolisthesis",
    "Subchondral sclerosis",
    "Surgical implant",
    "Vertebral collapse",
    "Foreign body",
    "Other lesions",
)

dataset_type = 'CocoDataset'
data_root = 'data/spinexr/'
metainfo = dict(classes=CLASSES)

train_dataloader = dict(
    batch_size=1,
    num_workers=2,
    persistent_workers=False,
    dataset=dict(
        type=dataset_type,
        metainfo=metainfo,
        data_root=data_root,
        ann_file='annotations/train.json',
        data_prefix=dict(img='images/train/'),
        filter_cfg=dict(filter_empty_gt=True, min_size=32),
    ),
)

val_dataloader = dict(
    batch_size=1,
    num_workers=2,
    persistent_workers=False,
    dataset=dict(
        type=dataset_type,
        metainfo=metainfo,
        data_root=data_root,
        ann_file='annotations/val.json',
        data_prefix=dict(img='images/val/'),
        test_mode=True,
    ),
)

test_dataloader = dict(
    batch_size=1,
    num_workers=2,
    persistent_workers=False,
    dataset=dict(
        type=dataset_type,
        metainfo=metainfo,
        data_root=data_root,
        ann_file='annotations/val.json',
        data_prefix=dict(img='images/val/'),
        test_mode=True,
    ),
)

val_evaluator = dict(type='CocoMetric', ann_file=data_root + 'annotations/val.json', metric='bbox')
test_evaluator = val_evaluator

# Set number of classes for Sparse R-CNN head
model = dict(
    roi_head=dict(
        # Replace bbox_head entries to set num_classes while keeping base structure
        bbox_head=[
            dict(
                type='DIIHead',
                num_classes=len(CLASSES),
                num_ffn_fcs=2,
                num_heads=8,
                num_cls_fcs=1,
                num_reg_fcs=3,
                feedforward_channels=2048,
                in_channels=256,
                dropout=0.0,
                ffn_act_cfg=dict(type='ReLU', inplace=True),
                dynamic_conv_cfg=dict(
                    type='DynamicConv',
                    in_channels=256,
                    feat_channels=64,
                    out_channels=256,
                    input_feat_shape=7,
                    act_cfg=dict(type='ReLU', inplace=True),
                    norm_cfg=dict(type='LN')),
                loss_bbox=dict(type='L1Loss', loss_weight=5.0),
                loss_iou=dict(type='GIoULoss', loss_weight=2.0),
                loss_cls=dict(
                    type='FocalLoss',
                    use_sigmoid=True,
                    gamma=2.0,
                    alpha=0.25,
                    loss_weight=2.0),
                bbox_coder=dict(
                    type='DeltaXYWHBBoxCoder',
                    clip_border=False,
                    target_means=[0., 0., 0., 0.],
                    target_stds=[0.5, 0.5, 1., 1.]),
            ) for _ in range(6)
        ]
    )
)

# Optimizer: use AdamW with gradient clipping (as in base), keep AMP
optim_wrapper = dict(
    type='AmpOptimWrapper',
    optimizer=dict(type='AdamW', lr=2.5e-05, weight_decay=1e-4),
    clip_grad=dict(max_norm=1, norm_type=2)
)

train_cfg = dict(max_epochs=36, val_interval=1)

default_hooks = dict(
    logger=dict(interval=50),
    checkpoint=dict(interval=1, max_keep_ckpts=3, save_best='coco/bbox_mAP'),
)

visualizer = dict(vis_backends=[
    dict(type='LocalVisBackend'),
    dict(type='TensorboardVisBackend'),
])

# Optional: stop early if mAP stalls; safe to remove if unavailable
custom_hooks = [
    dict(
        type='EarlyStoppingHook',
        monitor='coco/bbox_mAP',
        rule='greater',
        patience=5,
        min_delta=0.001,
        priority=50,
    ),
]
