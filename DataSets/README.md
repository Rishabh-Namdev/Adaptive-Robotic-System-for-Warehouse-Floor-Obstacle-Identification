# DataSets

| File | What it is |
|---|---|
| `best.pt` | **Trained obstacle detector**: YOLOv8-L fine-tuned for 50 epochs on the dataset below. All scripts use this file by default. |
| `data.yaml` | YOLOv8 dataset config (6 classes) |
| `README.dataset.txt`, `README.roboflow.txt` | Original dataset notes and license from Roboflow |

## Dataset

**main2 v1** on Roboflow Universe: <https://universe.roboflow.com/xyz-rtzwg/main2> (license: CC BY 4.0)

- 2,071 images (after 3× augmentation), resized to 640×640, YOLOv8 format
- 6 classes: `bag`, `ball`, `black shoes`, `bottle`, `mug`, `white shoes`

The images aren't stored in this repo. To download them (and retrain), set your own Roboflow API key and run:

```bash
export ROBOFLOW_API_KEY=your_key
python Codes/laptop/train.py
```
