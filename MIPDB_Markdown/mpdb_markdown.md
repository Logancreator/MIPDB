[TOC]
# MIPDB: A High-Quality Keypoint Annotation Dataset and Benchmark for Maize in Complex Field Scenes

This document describes the MIPDB dataset, its annotation scope and rules, and how to access and use the released resources. Step-by-step instructions for the Labelme interface and additional collection and platform details are provided in the appendices.

MIPDB stands for the **Maize Image Phenotyping Database**.

Authors: Jianye Chang, Panpan Wang, Wenpeng Deng, Mengtao Wang, Feng Qin, Zhihao Hou, Jason John Walsh, Eleni Mangina, Sonia Negrão, Yun Zhou, Ting Yang, Zhen Zhang, Hailin Liu, and Jue Ruan. Chang, Wang, and Deng contributed equally. Corresponding authors: Zhen Zhang, Hailin Liu, and Jue Ruan.

## 1. Dataset overview and scope

MIPDB contains 35,739 field-acquired RGB images collected from 2021 to 2024: 28,532 handheld DSLR images and 7,207 UAV images. Structured point-line annotations are available for 17,697 images, including 14,855 DSLR images and 2,842 UAV images.

MIPDB is primarily a structural point-line and keypoint dataset for maize pose estimation and phenotypic analysis. Bounding boxes derived from point-line annotations and the separate segmentation experiment are auxiliary resources, not exhaustive annotations of every plant visible in every image.

> **Scope and limitation of the annotation protocol.** The original annotation campaign used visual judgment to select foreground plants; it did not record fixed pixel-size, camera-distance, or occlusion thresholds. The rules below document the operational decisions for reproducible re-annotation and future dataset extensions. They should not be read as measurements retrospectively applied to the original annotations.

## 2. Annotation protocol

### 2.1 Foreground-plant inclusion and exclusion

The annotation unit is an individually identifiable maize plant in the image. The foreground includes, at a minimum, the four plants corresponding to the 2×2 acquisition grid, together with other clearly structured plants situated approximately on the same horizontal plane as the foreground unit. A plant is included when it can be attributed to one plant instance and at least one stem segment and one leaf midrib can be followed reliably in the visible image.

The protocol does not use camera distance as a direct criterion, because the same physical plant can occupy different numbers of pixels in DSLR and UAV images. Instead, visibility and instance identifiability are assessed in image coordinates.

| Image condition | Annotation rule |
|---|---|
| An individual plant is identifiable, with at least one stem segment and one leaf midrib reliably traceable | Include the plant and annotate all traceable organs. |
| A plant is visible only as an unidentifiable fragment, or cannot be assigned to one plant instance | Exclude it from instance-level keypoint annotation. |
| A background plant is identifiable but is outside the foreground acquisition unit | Exclude it unless the image is designated for exhaustive-scene annotation. Record this as an exclusion rather than treating it as a confirmed negative plant. |
| A plant is partially occluded, but the visible organ and its continuation can be attributed to the same plant | Preserve the plant ID. Trace through the occluded interval only when the visible continuation or leaf tip establishes clear anatomical continuity; otherwise annotate only the visible attributable segment. |
| Two plants overlap and their stems or midribs cannot be assigned unambiguously | Annotate only the unambiguous portions; do not merge the two plants into one instance. If no unambiguous portion remains, exclude the fragment. |
| A leaf tip is completely hidden, truncated by the image boundary, or not reliably discernible | Stop at the last point supported by visual evidence and do not infer an unsupported continuation. |
| The plant is too small or blurred for reliable instance attribution | Exclude it and record the reason as `unidentifiable` or `insufficient_visible_structure`, rather than using an arbitrary pixel threshold. |

For a future quantitative re-annotation audit, each image should additionally record the foreground acquisition unit, plant instance ID, visibility status, occlusion status, image-boundary truncation, and exclusion reason. A fixed minimum visible-length or pixel-size threshold should be selected from an audited pilot subset before it is applied to the full dataset; it must not be introduced retrospectively without measuring its effect on different growth stages and both imaging modalities.

### 2.2 Plant IDs and annotation representation

Plants in each image are organized into a 2×2 grid based on the orientation of a numbered plate in the lower-left corner. This angle is mapped to the physical positions of plants, and the remaining three viewing angles are defined by 90°, 180°, and 270° rotations. By annotating only the numbered plates at each angle, IDs can be inferred for plants without visible plates. After verifying all IDs, a plant-ID file is exported.

<figure align=center>
    <img src="labelme.assets\1686627063069.png" >
    <img src="labelme.assets\1686708692203.jpg" >
</figure>

Labelme lines are manually clicked point-line annotations. Stems use integer plant IDs, such as `1`, `2`, or `3`; leaves use the pattern `plantID-y`, such as `1-y` or `2-y`. The shared plant ID links each leaf line to its parent plant instance.

![](labelme.assets\1686620105894.jpg)

For model-format conversion, manually clicked points may be densified or resampled into a fixed number of points. Manually clicked points and generated points must therefore be distinguished; generated points are not additional independent manual observations.

### 2.3 Occlusion, overlap, and unlabeled plants

For overlap or partial occlusion, preserve the plant ID and annotate only portions that can be assigned to that plant. A hidden interval may be connected only when a visible leaf tip or continuation establishes clear anatomical continuity. Otherwise, stop at the last point supported by visual evidence.

The released point-line annotations are positive instance annotations, not exhaustive masks of every plant visible in every image. Consequently, an unannotated background plant must not automatically be interpreted as a true negative in detection or recall calculations. Recall reported on the annotated subset should be described as **annotated-set recall**, rather than absolute scene recall. Exhaustive-scene detection evaluation requires either complete annotation of all eligible plants or an exclusion/ignore mask for unannotated regions.

### 2.4 Quality-control limitations and future audits

During the original campaign, 5% of each annotator's images were rechecked and 15% of derived bounding boxes were inspected as routine error checks. However, the original records did not retain a formal pass threshold, per-image error rate, independent double-annotation set, or complete re-annotation log. These checks should therefore not be interpreted as a retrospective estimate of annotation completeness or inter-annotator agreement.

For reproducible future audits, errors should be recorded as missing or incorrectly linked plant instances, stem or midrib traces that depart from visible structure, and bounding boxes that do not enclose the annotated instance. An image with a substantive error should be returned for full re-annotation and rechecked; repeated errors within an annotator's batch should trigger review of the remaining batch. Independent double annotation on a predefined subset should be used to estimate inter-annotator agreement.

## 3. Dataset access and presentation

### 3.1 Website and access

MIPDB is publicly accessible at [http://phenomics.agis.org.cn](http://phenomics.agis.org.cn). The website provides dataset browsing, annotation visualization, and batch access to images and annotation files. Users should consult the website for the current access and download procedure.

### 3.2 Data visualization

The visualization module has two subcomponents: image display and annotation display. Images are grouped by acquisition time (e.g., quarterly), and users can click any image to view its annotations.

<figure align=center>
    <img src="labelme.assets\1686627380270.png" >
</figure>

## Appendix A. Data collection details

The dataset uses two RGB imaging setups: a handheld DSLR camera and a camera mounted on a small drone. The drone captures large-scale canopy images from above, while the handheld camera captures near-field side views of individual plants.

### A.1 Handheld DSLR camera

The handheld camera is used to collect small-area side-view images of maize plants. The shooting frequency and angle are adjusted according to growth stage. For each plot, four plants (top, bottom, left, right) are used, and images are captured from four angles (0°, 90°, 180°, 270°), one photo per angle.

<figure align=center>
    <img src="labelme.assets\DSC_4998@0.5x.jpg" width="400"  height = "300">
    <img src="labelme.assets/DSC_4999@0.5x.jpg" width="400"  height = "300">
    <img src="labelme.assets/DSC_5000@0.5x.jpg" width="400"  height = "300">
    <img src="labelme.assets/DSC_5001@0.5x.jpg" width="400"  height = "300">
</figure>

### A.2 Unmanned Aerial Vehicle (UAV)

Drone acquisitions are synchronized in time and frequency with the handheld camera. Two flight configurations are used: one with <10% image overlap for annotation and deep-learning datasets, and one with >60% overlap for image mosaicking. The drone camera is kept at a 90° nadir angle.

<figure align=center>
    <img src="labelme.assets\1686626696463.png" >
    <img src="labelme.assets\1686700043840.jpg" >
</figure>

## Appendix B. Labelme step-by-step operation

The following steps describe the Labelme operation after the foreground-plant decision has been made. Labelme is the annotation tool; it does not determine which plants should be included.

### B.1 Open the image

Open the image in Labelme.

![本地路径](labelme.assets/1686490320656.jpg)

### B.2 Choose Create LineStrip

From the menu, select Edit → Create LineStrip.

![本地路径](labelme.assets/1686490410777.jpg)

### B.3 Assign labels

Stem labels use integer IDs, for example `1`, `2`, `3`, `4`, …

![本地路径](labelme.assets/1686490486552.jpg)

Leaf labels use the pattern `plantID-y`, for example `1-y`, `2-y`, `3-y`, `4-y`, …

![本地路径](labelme.assets/1686490535956.jpg)

All leaves belonging to the first maize plant are labeled `1-y`, and so on for other plants. A hidden segment may be connected only when the visible continuation or leaf tip provides clear anatomical continuity; otherwise, the hidden part is not reconstructed.

### B.4 Save the annotation

Save the JSON file to the same folder as the image, using the same filename prefix.

![本地路径](labelme.assets/1686490577182.jpg)

## Appendix C. Phenotypic database architecture

### C.1 Design and implementation

The MIPDB website has three components: a database, a frontend, and a backend. MongoDB manages dataset metadata. The frontend is built with Vue 3 and TypeScript, while the backend uses FastAPI to handle queries from the frontend.

The platform follows a browser/server (B/S) architecture, with presentation, data-logic, and data-access layers:

- **Presentation layer:** the frontend for browsing and querying the dataset.
- **Data-logic layer:** the backend for handling application queries and processing.
- **Data-access layer:** the database for metadata storage, retrieval, and queries.

<figure align=center>
    <img src="labelme.assets\1686712979878.jpg" >
</figure>

### C.2 Metadata and annotation records

Image and annotation metadata are organized in the database by data-collection season. The manuscript's example of a Labelme JSON record uploaded to MIPDB shows four sections: basic information, annotation details, image information, and metadata. In the annotation details, an integer label such as `1` denotes a stem, while `1-y` denotes a leaf associated with stem 1.

### C.3 Website functions

The website lets users browse the dataset, visualize annotations, and batch-download images and their annotations. Its homepage presents dataset statistics grouped by imaging modality.

## Acknowledgements

We thank all users who view and use this dataset. Your feedback and use cases motivate us to continue data collection and to improve this resource. We also encourage you to develop new algorithms and pipelines based on this dataset, including traditional image-processing methods and deep learning models.

If you have any questions or suggestions, please feel free to contact us:

E-mail: jianyechang6511@163.com; ruanjue@caas.cn