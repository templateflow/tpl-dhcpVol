# Unbiased and temporally consistent morphological atlas of neonatal brain development

A spatio-temporal atlas of the neonatal brain, built by Schuh et al. (2018) from the T1-weighted
and T2-weighted MRI scans of 275 neonates of the Developing Human Connectome Project (dHCP): for
each week of postmenstrual age from 36 to 44, mean T1w and T2w images, a brain mask, and
segmentations into 87 structures and 9 tissue classes, as hard labels and as probability maps. The
authors' acknowledgement says the work was done in the Biomedical Image Analysis (BioMedIA) group
of Imperial College London; their `datacite.yml` lists 13 of the 16 authors at King's College
London. They distribute the atlas in their GIN repository
https://gin.g-node.org/BioMedIA/dhcp-volumetric-atlas-groupwise
(https://doi.org/10.12751/g-node.d2b353). Each week is a cohort of this template, with its own
folder (`cohort-<N>/`). TemplateFlow's other dHCP templates are cortical surface atlases: dhcpAsym
(Bozek et al., 2018), which the authors' README calls "a cortical surface atlas following a related
but different approach", and dhcpSym, for weeks 28 to 44.

## Participants

275 neonates of the dHCP, one scan each, "between 35 and 44 weeks post-menstrual age (PMA)"
(Schuh et al., 2018), selected from 495 scans of 474 participants by image quality, the presence of
both a T1w and a T2w image, a first scan only, and age: 35 weeks PMA or more, at most 4 weeks after
birth. A paediatric neuroradiologist checked every image for abnormalities. By the authors'
`config/sessions.csv`, they were born at 31.7 to 42.1 weeks of gestation (mean 39.3) and scanned at
35.0 to 44.7 weeks PMA (mean 40.1). The paper calls them "275 healthy neonates" and, in a figure
caption, "275 term-born neonates", but 37 were born before 37 weeks. No source gives their sex.
They were scanned at St. Thomas Hospital, London, on a Philips 3 T scanner with a dedicated
neonatal head coil (Hughes et al., 2017), without sedation, during natural sleep: T2w turbo spin
echo (TR 12 s, TE 156 ms) and T1w inversion recovery turbo spin echo (TR 4.8 s, TE 8.7 ms), with
overlapping 0.8 × 0.8 × 1.6 mm slices, reconstructed with motion correction to 0.5 mm voxels
(Cordero-Grande et al., 2018).

A cohort is a time point of a kernel regression, not an age range: each scan enters the average of
a week with a Gaussian weight of its PMA at scan, centred on the week, of a width σ set for that week
and truncated below a threshold. The authors' `config/weights-ga_<N>.tsv` list the scans of each week:

| Cohort | σ (weeks) | Scans listed | Their PMA at scan (weeks) | Weighted mean PMA | Authors' folder |
|---|---|---|---|---|---|
| 36 | 1.64 | 127 | 35.0 to 40.1 | 37.1 | `ga_36` |
| 37 | 1.31 | 139 | 35.0 to 40.3 | 37.5 | `ga_37` |
| 38 | 1.00 | 155 | 35.0 to 40.7 | 38.3 | `ga_38` |
| 39 | 0.77 | 157 | 36.9 to 41.1 | 39.1 | `ga_39` |
| 40 | 0.64 | 162 | 38.3 to 41.7 | 40.0 | `ga_40` |
| 41 | 0.73 | 178 | 39.0 to 43.0 | 41.0 | `ga_41` |
| 42 | 0.86 | 166 | 39.7 to 44.7 | 41.7 | `ga_42` |
| 43 | 1.18 | 156 | 40.0 to 44.7 | 42.3 | `ga_43` |
| 44 | 1.50 | 148 | 40.3 to 44.7 | 42.7 | `ga_44` |

The weeks share scans, and the scans of a week span 3.4 to 5.7 weeks of PMA. The paper says that
"at each time point of our new atlases, 196 anatomies are being averaged"; no source explains the
difference, and `tpl-dhcpVol_cohorts.tsv` gives `sample_size` as n/a. The authors' README calls the
weeks "gestational age 36 to 44 weeks"; the paper names them by PMA and the weights follow the PMA at
scan, so the cohorts table gives them as postmenstrual ages.

## Methods

Schuh et al. (2018) describe the method; the authors built the atlas with `mirtk construct-atlas`
of MIRTK v2.0 (https://github.com/BioMedIA/MIRTK/releases/tag/v2.0.0) and the parameters of
`config/params.json`. Each scan went through the dHCP's neonatal pipeline (Makropoulos et al.,
2018): brain extraction, bias field correction and a Draw-EM segmentation (Makropoulos et al., 2014)
into 9 tissue classes and 87 regions, derived from the 50 regions of the manually labelled
atlases of Gousias et al. (2012). Each image was aligned rigidly to the 40-week template of Serag et
al. (2012), then affinely to all the others, into a mean reference space without differences in
brain size. In each of 8 iterations, every T2w image was then registered to the previous average at
its own age (symmetric diffeomorphic free-form deformations with stationary velocity fields, control
points down to 2 mm apart), and each week's average was recomputed from the deformed images with the
kernel weights above; the mean shape and the deformations between weeks were estimated together, so
that the weeks are consistent in time. The mean T1w and T2w images were sharpened with ITK's
Laplacian sharpening.

The authors call the probability maps "posterior maps" and the mask an "Average brain extraction
mask", but do not say how these or the hard segmentations were made. In the tissue maps of week 40,
each labelled voxel holds a class of highest probability; labelled voxels sum to one half or more,
unlabelled ones to one half or less, which suggests the rule (an inference). Tissue 4 and
structures 84 and 85 are background classes, distinct from the unlabelled 0. The mask is not a
thresholded segmentation: in week 40, 120,296 of its voxels are labelled 0, 84 or 85, and 16,266
voxels of other structures lie outside it.

The weeks share coordinates: in the authors' words, "all images are in a common global reference
coordinate system", and so "do not reflect global differences in average brain size between
different atlas time points". The paper's templates "are rescaled afterwards to reflect global volume
changes"; the released ones are not, and the authors distribute instead the anisotropic scaling of
each week (`scale/ga_<N>.dof`; factors 0.93 to 0.95 at week 36, 1.03 at week 44), with MIRTK commands
that apply it. No source relates these coordinates to MNI-152.

## Files

The images come from the authors' GIN repository, unchanged since August 2018 (`master`, tag
`2018.8.20`). Taylor Salo added them to TemplateFlow in February 2024
(templateflow/templateflow#165; `scripts/sanitize.py`), flipped from LAS to RAS on the same world
grid. The masks and hard segmentations hold the authors' voxels. Each probability map stacks the
authors' maps of a week (integers from 0 to 10000) into a 4D image, volume k for label k, divided by
10000; it reads as the authors' values divided by 10000 within 7.6e-6, and is kept. The lookup
tables come from the authors' IRTK segment tables; TemplateFlow 2.0 keeps index, name and colour,
and drops their display opacity and visibility.

In December 2026 (see `CHANGES`), the 18 T1w and T2w images were written again with the authors'
int16 values, 0 to 10000, without scaling (`scripts/restore_anat.py`): the copies of 2024 had
`scl_slope` 0.15259 and `scl_inter` 5000.076, and read up to 0.0763 off them. All 63 images now carry
sform and qform codes 5 (template) instead of 4 (MNI152): the atlas has a coordinate system of its
own, which all its weeks share, not MNI-152's (`scripts/set_xform_codes.py`). The 18 hard
segmentations are stored as int16 instead of uint8, with the same labels (`scripts/set_storage.py`).
The masks and probability maps keep their data. TemplateFlow 2.0 adds `res-1` to every image name;
the old names serve the same files as the new ones, fixed images included. It also adds the cohorts
table and removes `tpl-dhcpVol_dseg.json` and `tpl-dhcpVol_probseg.json`, which described the former
columns.

Each week's files are in `cohort-<N>/`, with names that begin with `tpl-dhcpVol_cohort-<N>_`:

| Files | Content | Authors' files |
|---|---|---|
| `res-1_{T1w,T2w}.nii.gz` | Mean T1w and T2w, sharpened, 202 × 274 × 217 voxels of 0.5 mm | `mean/ga_<N>/template_t{1,2}` |
| `res-1_desc-brain_mask.nii.gz` | Brain mask | `mean/ga_<N>/mask` |
| `res-1_desc-{structures,tissues}_dseg.nii.gz` | Hard segmentations: 87 structures, 9 tissue classes | `mean/ga_<N>/{structures,tissues}` |
| `res-1_desc-{structures,tissues}_probseg.nii.gz` | Probability maps, 87 and 9 volumes | `{structures,tissues}/ga_<N>/` |
| `tpl-dhcpVol_desc-{structures,tissues}_{dseg,probseg}.tsv` (top folder) | Lookup tables | `config/{structures,tissues}.txt` |

The authors also distribute the unsharpened means (`average_t1`, `average_t2`), the global affine
transforms (`global/`), the scalings (`scale/`) and the ages and weights of the scans (`config/`),
which TemplateFlow does not hold.

## License

CC BY 4.0 (`CC-BY-4.0`, in `LICENSE`), as the README, `LICENSE.md` and `datacite.yml` of the
authors' GIN repository and the DataCite record of its DOI state. Their README gives Schuh et al.
(2018) as the citation of the atlas.

## References

- Bozek J, Makropoulos A, Schuh A, Fitzgibbon S, Wright R, Glasser MF, Coalson TS,
  O'Muircheartaigh J, Hutter J, Price AN, Cordero-Grande L, Teixeira RPAG, Hughes E, Tusor N,
  Baruteau KP, Rutherford MA, Edwards AD, Hajnal JV, Smith SM, Rueckert D, Jenkinson M, Robinson EC
  (2018). Construction of a neonatal cortical surface atlas using Multimodal Surface Matching in the
  Developing Human Connectome Project. NeuroImage 179:11-29.
  https://doi.org/10.1016/j.neuroimage.2018.06.018
- Cordero-Grande L, Hughes EJ, Hutter J, Price AN, Hajnal JV (2018). Three-dimensional motion
  corrected sensitivity encoding reconstruction for multi-shot multi-slice MRI: Application to
  neonatal brain imaging. Magn Reson Med 79(3):1365-1376. https://doi.org/10.1002/mrm.26796
- Gousias IS, Edwards AD, Rutherford MA, Counsell SJ, Hajnal JV, Rueckert D, Hammers A (2012).
  Magnetic resonance imaging of the newborn brain: Manual segmentation of labelled atlases in
  term-born and preterm infants. NeuroImage 62(3):1499-1509.
  https://doi.org/10.1016/j.neuroimage.2012.05.083
- Hughes EJ, Winchman T, Padormo F, Teixeira R, Wurie J, Sharma M, Fox M, Hutter J,
  Cordero-Grande L, Price AN, Allsop J, Bueno-Conde J, Tusor N, Arichi T, Edwards AD, Rutherford MA,
  Counsell SJ, Hajnal JV (2017). A dedicated neonatal brain imaging system. Magn Reson Med
  78(2):794-804. https://doi.org/10.1002/mrm.26462
- Makropoulos A, Gousias IS, Ledig C, Aljabar P, Serag A, Hajnal JV, Edwards AD, Counsell SJ,
  Rueckert D (2014). Automatic whole brain MRI segmentation of the developing neonatal brain. IEEE
  Trans Med Imaging 33(9):1818-1831. https://doi.org/10.1109/TMI.2014.2322280
- Makropoulos A, Robinson EC, Schuh A, Wright R, Fitzgibbon S, Bozek J, Counsell SJ, Steinweg J,
  Vecchiato K, Passerat-Palmbach J, Lenz G, Mortari F, Tenev T, Duff EP, Bastiani M,
  Cordero-Grande L, Hughes E, Tusor N, Tournier J-D, Hutter J, Price AN, Teixeira RPAG,
  Murgasova M, Victor S, Kelly C, Rutherford MA, Smith SM, Edwards AD, Hajnal JV, Jenkinson M,
  Rueckert D (2018). The developing human connectome project: A minimal processing pipeline for
  neonatal cortical surface reconstruction. NeuroImage 173:88-112.
  https://doi.org/10.1016/j.neuroimage.2018.01.054
- Schuh A, Makropoulos A, Robinson EC, Cordero-Grande L, Hughes E, Hutter J, Price AN, Murgasova M,
  Teixeira RPAG, Tusor N, Steinweg JK, Victor S, Rutherford MA, Hajnal JV, Edwards AD, Rueckert D
  (2018). Unbiased construction of a temporally consistent morphological atlas of neonatal brain
  development. bioRxiv 251512. https://doi.org/10.1101/251512
- Serag A, Aljabar P, Ball G, Counsell SJ, Boardman JP, Rutherford MA, Edwards AD, Hajnal JV,
  Rueckert D (2012). Construction of a consistent high-definition spatio-temporal atlas of the
  developing brain using adaptive kernel regression. NeuroImage 59(3):2255-2265.
  https://doi.org/10.1016/j.neuroimage.2011.09.062
