import sys

def main():
    try:
        import torch
    except Exception as e:
        print("PyTorch import error:", e)
        sys.exit(1)

    print("Python:", sys.version)
    print("CUDA available:", torch.cuda.is_available())
    if torch.cuda.is_available():
        try:
            print("CUDA device:", torch.cuda.get_device_name(0))
        except Exception:
            pass

    try:
        import mmdet, mmcv, mmengine
        print("mmdet:", mmdet.__version__)
        print("mmcv:", mmcv.__version__)
        print("mmengine:", mmengine.__version__)
    except Exception as e:
        print("MMDet stack import error:", e)

if __name__ == "__main__":
    main()

