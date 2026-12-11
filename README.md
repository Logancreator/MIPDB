# MIPDB

**MIPDB (Maize Image Phenotyping Database)** is a field-image dataset and
benchmark for structural maize phenotyping. This repository provides
preprocessing tools, documentation, and detection and pose-estimation model
checkpoints.

<p align="center">
  <img src="./src/overview.png" alt="MIPDB collection, annotation, detection, pose-estimation, and generalization workflow" width="90%">
</p>

## Dataset at a glance

- **35,739** field-acquired RGB images collected from 2021 to 2024:
  **28,532** handheld DSLR images and **7,207** UAV images.
- **17,697** images have structured point-line annotations:
  **14,855** DSLR and **2,842** UAV images, with approximately **1.18 million**
  skeleton keypoints.
- The annotations trace maize stems and leaf midribs and retain their
  connectivity for plant-structure analysis. Bounding boxes are derived from
  these annotations and are an auxiliary detection resource.

The dataset can be browsed and downloaded from the
[MIPDB website](http://phenomics.agis.org.cn), which also provides annotation
visualization and batch downloads. The image dataset itself is hosted on the
website, not in this Git repository.

## Research benchmark

The primary contribution is structural pose estimation from point-line
annotations. Detection is an auxiliary task using boxes derived from those
annotations; it is not an independent, exhaustively labeled scene-detection
dataset.

| Task and protocol | DSLR | UAV |
| --- | ---: | ---: |
| Detection, YOLOv26m mAP@[50:95] (primary detection metric) | 62.6% ± 0.6% | 56.2% ± 0.5% |
| Top-down pose, ViT-Pose mLD (px; ground-truth boxes) | 3.184 ± 0.043 | 6.288 ± 0.133 |
| Top-down pose, ViT-Pose polyIoU@0.1 (ground-truth boxes) | 0.890 ± 0.001 | 0.879 ± 0.001 |
| Top-down pose, ViT-Pose AssocF1 (ground-truth boxes) | 0.868 ± 0.002 | 0.809 ± 0.004 |
| Self-detection pose, YOLOv26-Pose mLD (px) | 3.811 ± 0.055 | 8.360 ± 0.202 |
| Self-detection pose, YOLOv26-Pose AssocF1 | 0.675 ± 0.003 | 0.591 ± 0.004 |

Values are bootstrap point estimates ± standard error from Supplementary File
3. Detection boxes are derived from point-line annotations. Pose results using
ground-truth boxes and methods that predict their own detections use different
input assumptions; compare results within the same track. Point-wise PCK and
OKS scores are also reported, but should be interpreted alongside the
curve- and topology-aware metrics.

## Annotation scope and evaluation

The foreground unit includes at least the four plants in the 2×2 acquisition
grid, plus other clearly structured plants on approximately the same plane
when an individual plant can be identified and a stem segment and leaf midrib
can be followed. For overlap or occlusion, annotate only portions attributable
to that plant; connect a hidden interval only when visible evidence supports
the anatomical continuity.

The original campaign used visual judgment and did not record fixed pixel-size,
camera-distance, or occlusion thresholds. The point-line annotations are
positive instance annotations, **not exhaustive scene labels**. An unannotated
background plant must not automatically be treated as a true negative; report
recall on this subset as **annotated-set recall**, not absolute scene recall.
The 5% image recheck and 15% bounding-box inspection were routine error checks,
not a formal completeness or inter-annotator-agreement study.

For the full protocol, Labelme guide, quality-control limitations, and
re-annotation guidance, see
[`MIPDB_Markdown/mpdb_markdown.md`](./MIPDB_Markdown/mpdb_markdown.md).

## Example predictions

Revised-manuscript examples show YOLOv26-Pose predictions for DSLR and UAV
images across maize growth stages. Each panel compares the raw image,
bounding-box ground truth and predictions, and pose ground truth and
predictions.

<p align="center">
  <img src="./src/dslr.png" alt="YOLOv26-Pose predictions on DSLR maize images at three growth stages" width="49%">
  <img src="./src/uav.png" alt="YOLOv26-Pose predictions on UAV maize images at three growth stages" width="49%">
</p>

## Repository contents

| Path | Description |
| --- | --- |
| [`Model/`](./Model) | Detection and pose-estimation checkpoints for DSLR and UAV images |
| [`Script/Dataset_Preprocess/`](./Script/Dataset_Preprocess) | Current task-specific Labelme conversion and UAV tiling tools; see its README |
| [`Script/Viz/`](./Script/Viz) | Dataset statistics and visualization |
| [`Script/Fit/`](./Script/Fit) | Growth-stage regression utility and example output |
| [`Script/Stage2Folder/`](./Script/Stage2Folder) | Growth-stage file-splitting utilities |
| [`Script/Archive/`](./Script/Archive) | Archived conversion code; not the current preprocessing workflow |
| [`MIPDB_Markdown/`](./MIPDB_Markdown) | Annotation protocol and Labelme guide |
| [`Reference/`](./Reference) | Related reference papers |

## Model checkpoints

All listed checkpoints are in [`Model/`](./Model); pose weights do not need to
be downloaded from a separate Drive folder.

- **Detection**
  - DSLR: `dslr_detect_{v5,v8,v11,v26,rt_detr}-best.pt`
  - UAV: `uav_detect_{v5,v8,v11,v26,rt_detr}-best.pt`
  - UAV split setting: `uav_split_detect_{v5,v8,v11,v26,rt_detr}-best.pt`
  - Merged maize detection: `merge_maize_detect_v26-best.pt`
- **Pose estimation**
  - DSLR and UAV checkpoints are available for HRNet, PFLO, PointLineNet,
    ViTPose, and YOLOv26-Pose (`dslr_pose_*` and `uav_pose_*`).
- **Separate experimental artifact**
  - `dslr_seg_segformer-best.pth` is retained from a separate segmentation
    experiment. Segmentation was removed from the revised manuscript and is
    not part of the core MIPDB benchmark.

Checkpoint filenames identify the model family and imaging split. Check the
associated model or training configuration before comparing variants.

## Preprocessing

The current preprocessing commands are independent alternatives, not a single
sequential pipeline. They convert Labelme annotations to YOLO pose, plant
detection, or COCO keypoint formats; the UAV command also supports image
tiling. Read
[`Script/Dataset_Preprocess/README.md`](./Script/Dataset_Preprocess/README.md)
and check each command's `--help` output before conversion. Do not mix outputs
from different branches without recording their settings.

## Paper and citation

> **MIPDB: A High-Quality Keypoint Annotation Dataset and Benchmark for Maize
> in Complex Field Scenes**
>
> Jianye Chang, Panpan Wang, Wenpeng Deng, Mengtao Wang, Feng Qin, Zhihao
> Hou, Jason John Walsh, Eleni Mangina, Sonia Negrão, Yun Zhou, Ting Yang,
> Zhen Zhang, Hailin Liu, and Jue Ruan.

The manuscript is under revision; publication and DOI details are not yet
available in this repository. Please use the paper title and authors above
until the final citation is available.

## Contact

For questions about MIPDB, contact jianye.chang@ucdconnect.ie.
