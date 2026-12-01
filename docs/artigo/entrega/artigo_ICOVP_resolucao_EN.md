# How Many Pixels Are Enough? Sensitivity of Video-Based Modal Analysis to Spatial Resolution and Illumination, with Digital Downsampling Checked Against Optical Zoom

**João Manoel Borges de Souza**² [0009-0005-6539-3807], **Joelderson Gomes Cardim Monteiro**¹ [0009-0006-1894-2268], **Alexandre Luiz Amarante Mesquita**¹ [0000-0001-5605-8381] and **Leonardo Dantas Rodrigues**¹ [0000-0002-5502-1971]

¹ Graduate Program in Mechanical Engineering (PPGEM), Institute of Technology, Federal University of Pará, Belém, PA, Brazil
² Faculty of Mechanical Engineering (FEM), Institute of Technology, Federal University of Pará, Belém, PA, Brazil
Corresponding author: [e-mail]

**Abstract.** The quality of modal parameters extracted from video depends on two acquisition factors acting along the same causal chain: illumination sets the edge contrast and, under automatic exposure, the sensor gain and noise, while the pixel-to-millimeter ratio sets how many pixels the displacement spans. This work quantifies the sensitivity of the fundamental frequency and of the first mode shape of a notched simply supported steel beam (840 mm span) to spatial resolution and illumination. The beam, driven by an electrodynamic shaker with white noise and a 20 Hz sine, was filmed in 4K at 119.88 fps under three illumination levels and two optical-zoom framings. The top edge is located with subpixel precision in every image column, and the modal parameters are obtained from the singular value decomposition of the space-time displacement matrix. Resolution was reduced digitally by area averaging, by factors of 1 to 96. The frequency was within 1.6% of the simultaneously measured driving-point FRF and changed by less than 0.08 of the spectral resolution at any reduction. Without smoothing, the mode shape stayed within 5% of its peak up to a 16-fold reduction and within 10% up to 24-fold, when the vibration spanned only 0.24–0.63 px; the MAC, however, remained above 0.98 for differences of 24%, and the modal curvature was not measurable at any resolution. At the same scale, the real full-span framing showed 3.8 to 9.4 times more noise than the digitally downsampled zoomed framing and missed the mode in two of three takes, so digital downsampling yields upper bounds for a real camera.

**Keywords:** Video-Based Vibration Measurement, Subpixel Edge Detection, Spatial Resolution, Sensitivity Analysis, Structural Health Monitoring.

## 1 Introduction

Damage alters the stiffness of a structure and, consequently, its modal parameters, which makes vibration-based methods a standard tool for structural health monitoring (SHM) [1]. Frequencies are global indicators, whereas the mode shape and, above all, its curvature carry the local information needed to locate damage [2]. Video-based measurement suits this purpose: every image column is a massless virtual sensor, giving a spatial density that contact instrumentation cannot reproduce [3–5].

The accuracy of such measurements, however, depends on acquisition choices. The pixel-to-millimeter ratio sets how many pixels a given displacement spans, while illumination sets the edge contrast and, with automatic exposure, the sensor gain; together they determine the uncertainty of the subpixel edge position, which propagates to the displacement series and to the modal parameters. In the field, the pixel-to-millimeter ratio is a design decision of the inspection: framing the whole structure is fast, whereas zooming in gains resolution at the cost of several takes [6]. Previous studies have examined frame rate and resolution with edge-based tracking [7] and full-field edge tracking for mode shapes [8], but most report frequencies and the MAC, which are known to be insensitive to local differences [9], and resolution is often lowered digitally to emulate poorer cameras without checking this against an actual change in framing.

This work quantifies how much resolution is needed to estimate the fundamental frequency and the first mode shape of a beam from video, using metrics that are not smoothed, and checks the digital reduction of resolution against an optical one. It uses the same laboratory beam as a companion study that compared four operational modal analysis identifiers at 240 fps [10], but a different recording session (4K at 119.88 fps) and a different question.

## 2 Methodology

### 2.1 Experimental Setup

A simply supported steel beam with an 840 mm span between support axes and a 24 mm × 5.6 mm rectangular cross-section (5.6 mm vertical, the height seen by the camera), with a transverse notch across its width [notch position and depth], was driven by a Brüel & Kjær 4809 shaker through a stinger, either with white noise (0–800 Hz) or with a 20 Hz sine. Force and acceleration at the excitation point were measured by a Type 8001 impedance head and acquired by a PULSE 3560-C system (2048 samples/s; H1 FRF from 0 to 800 Hz in 0.125 Hz lines). The beam was filmed by a Sony PXW-Z200 camera on a tripod, perpendicular to the vibration plane, in 3840 × 2160 px at 119.88 fps (H.264, 8 bit), under three illumination levels (no added light, medium and high, from an LED floodlight). Exposure was automatic: frame-wise metadata show apertures from f/2.8 to f/8, gains from 0 to 21 dB and, in some zoomed clips, exposure times from 1/356 to 1/120 s. Each acquisition record was matched to its video clip by recording time.

Two framings were used, with the mid-span at the image center: a full-span view (0.256 mm/px) and an optical-zoom view of the central 183 mm (0.0476 mm/px), i.e., 5.1–5.3 times more pixels per millimeter. That the zoom was optical rather than digital was checked from the spatial correlation of the temporal noise over a static background: it was 0.42–0.44 at a 1 px lag and null beyond 2 px in both framings, whereas a 5× digital enlargement would extend it to about 5 px. Table 1 lists the clips analyzed; none has an accelerometer in view.

**Table 1.** Video clips (camera file names) by framing, excitation and illumination.

| Framing | Excitation | No added light | Medium light | High light |
|---|---|---|---|---|
| Zoomed (central 183 mm) | 20 Hz sine | C1322 | C1323 | C1324 |
| Zoomed (central 183 mm) | White noise | C1319 | C1320 | C1321 |
| Full span | White noise | C1315 | C1316 | C1317 |

### 2.2 Displacement Extraction and Modal Parameters

After discarding the first 5 s of each clip, every frame is converted to grayscale and cropped to a region of interest (ROI) whose top lies just above the beam edge. Each column, taken every 2 px, is smoothed by a 5 × 5 Gaussian filter and differentiated vertically by the 3 × 3 Sobel operator, both in floating point; the edge is the first local maximum of |G_y| above a threshold, from top to bottom, refined by the vertex of the parabola through the three samples around it:

$$y = m + \frac{g_{-1} - g_{+1}}{2\,(g_{-1} - 2g_0 + g_{+1})}. \qquad (1)$$

On synthetic edges with a contrast of 150 gray levels, the error was below 0.003 px for an ideal edge and 0.03–0.08 px for an optical blur of σ = 1–3 px [11]. The column positions form a time × space matrix; after removing each column's mean and linear trend, its singular value decomposition [12] gives the temporal signal of the first component, whose spectrum (Hann window, parabolic interpolation of the log-magnitude peak) yields the frequency with an error below 0.016 of the spectral resolution Δf on synthetic signals, and the spatial vector, scaled by the median Hilbert envelope of the temporal signal over the active segment, which yields the mode shape in millimeters. The scale comes from the 5.6 mm beam height in each framing.

### 2.3 Digital Resolution Reduction

Each cropped frame is downsampled by a factor r ∈ {1, 2, 4, 5.2, 8, 16, 24, 32, 48, 64, 96} by area averaging, i.e., each r × r block becomes one 8-bit pixel, as in a sensor with larger pixels; the field of view is unchanged (Fig. 1). The smoothing kernel, the Sobel operator and the 2 px column step are kept in pixels of the reduced image, emulating a lower-resolution camera processed in the same way. Detected positions are mapped back to original pixels, x = (x_r + 0.5) r − 0.5, so that the scale, calibrated at full resolution, and the position along the span do not depend on r. The factor r = 5.2 brings the zoomed framing to the scale of the full-span one.

![](figuras/Fig1_reduction_example.png)

**Fig. 1.** The same portion of the beam (clip C1322) at r = 1, 8, 32 and 64; the image size of the crop is indicated.

### 2.4 Metrics

The reference of each clip is the same clip at r = 1. Because smoothing and the MAC hide local differences, the mode shape is assessed from the unsmoothed first singular vector, at the same physical positions: the RMS difference to r = 1, divided by the peak at r = 1; the shape noise, from the difference between the shapes of the two halves of the record; the residual per column, i.e., the temporal RMS of what remains after the first component; and the curvature noise, from the second difference of the half-record shapes, divided by the peak modal curvature A(π/L)². The MAC [9] is reported only for comparison.

## 3 Results and Discussion

### 3.1 Frequency

In the full-span takes with white noise, the driving-point FRF gave f₁ = 21.94–21.97 Hz. The video gave 21.744 and 21.616 Hz in the zoomed clips with the same configuration (C1319, C1321), recorded 10–18 min later, and 21.658 Hz in the full-span clip C1315, band-pass filtered (Sect. 3.5), recorded simultaneously with the FRF: 0.9–1.6% below the FRF, against spectral resolutions of 0.3% (video) and 0.6% (FRF). The 20 Hz sine produced a peak at 20.000 Hz, which confirms the video time base; in these clips the peak is the excitation frequency, about 2 Hz below resonance. An Euler–Bernoulli model with ideal supports would give 18.2 Hz, so the analytical model, not the video, deviates from the measured frequency, probably owing to the supports and the stinger.

The frequency was insensitive to resolution: up to r = 48 (an 80 × 16 px ROI) it changed by at most 0.008 Δf (below 0.001 Hz), and up to r = 96 (40 × 8 px) by at most 0.074 Δf (Fig. 2a). It is therefore of no use for choosing resolution.

![](figuras/Fig2_frequency_shape_vs_r.png)

**Fig. 2.** (a) Frequency change and (b) RMS difference of the unsmoothed mode shape with respect to r = 1, zoomed clips; dotted line: 5% of the peak.

### 3.2 Mode Shape

Without smoothing, the mode shape stayed within 5% of its peak up to r = 16 in all clips and within 10% up to r = 24 (Table 2, Fig. 2b), when the vibration spanned 0.24–0.63 px of the analyzed image. Beyond that it degraded quickly: 11–24% at r = 32 and 40–55% at r = 48. Frequency and shape therefore do not require amplitudes of several pixels: the decomposition combines thousands of frames and tens of columns, and the error of an individual position (0.03–0.08 px) averages out. Part of the 0.4–5% difference at r = 2–16 is noise of the reference itself, whose half-record shape noise was 0.2–2.8% of the peak. Clip C1320 was excluded: its first component was a slow drift (0.03 Hz) rather than the mode at every r.

**Table 2.** Largest reduction factor with |Δf| < Δf and shape difference within 5% and 10% of the peak, with the corresponding vibration amplitude in the analyzed image.

| Clip | Excitation | Light | f at r = 1 (Hz) | ≤ 5%: r (amplitude) | ≤ 10%: r (amplitude) | Difference at r = 32 / 48 |
|---|---|---|---|---|---|---|
| C1322 | 20 Hz sine | none | 20.000 | 24 (0.42 px) | 24 (0.42 px) | 11% / 44% |
| C1323 | 20 Hz sine | medium | 20.000 | 16 (0.63 px) | 24 (0.44 px) | 20% / 51% |
| C1324 | 20 Hz sine | high | 20.001 | 24 (0.46 px) | 24 (0.46 px) | 17% / 49% |
| C1319 | white noise | none | 21.744 | 16 (0.35 px) | 24 (0.24 px) | 12% / 40% |
| C1321 | white noise | high | 21.616 | 16 (0.46 px) | 24 (0.33 px) | 24% / 55% |

### 3.3 The MAC and Smoothing Hide Local Differences

On the same data, the MAC with respect to r = 1 was 0.984–0.996 at r = 32, for RMS differences of 11–24%, and 0.92–0.98 at r = 48, for differences of 40–55% (Fig. 3): by the usual criterion (MAC > 0.9) all these shapes would be deemed consistent. A Savitzky–Golay filter [13] with a window fixed in number of columns makes it worse, since the window grows in millimeters with r — from 4.9 mm at full resolution to 155 mm, 85% of the field, at r = 32. In a first analysis of these data, the MAC of smoothed shapes suggested that the shape was preserved up to r = 32; the unsmoothed metrics reduce this to r = 16–24.

![](figuras/Fig3_MAC_vs_difference.png)

**Fig. 3.** MAC with respect to r = 1 versus RMS difference of the unsmoothed mode shape, all reduction factors and zoomed clips; dotted line: MAC = 0.9.

### 3.4 Curvature

The curvature noise exceeded the peak modal curvature at every resolution and in every clip — from 9 × 10³–5 × 10⁵ times at r = 1 to 1.3–32 times at r = 96 (Fig. 4). It decreases with r because the column spacing grows and the second difference amplifies noise less, but the first-mode curvature over the central 183 mm is small (about 7 × 10⁻⁶ mm⁻¹ for a 0.5 mm amplitude). A resolution sufficient for frequency and mode shape thus does not ensure curvature-based damage detection, which requires a direct test, such as a known local anomaly introduced in the images.

![](figuras/Fig4_curvature_noise.png)

**Fig. 4.** Curvature noise relative to the peak modal curvature A(π/L)² versus reduction factor; dotted line: ratio of 1.

### 3.5 Illumination

At full resolution, the lack of light reduced the explained variance ratio (EVR) of the first component to 90.6% (sine) and 61.9% (white noise), against 99.7% and 98.9% with high light, and raised the residual per column from 0.010–0.020 mm to 0.062–0.087 mm (Fig. 5). The clips without added light were recorded with 19–21 dB of gain by the automatic exposure. At r = 2 their EVR rose to 98.8% and 98.9% and the residual fell to 0.011–0.023 mm: averaging 2 × 2 pixels already removes most of the sensor noise. Frequency and mode shape did not depend on illumination within the valid range. Because exposure was automatic, the effect attributed to light is that of the gain applied to compensate for it. At full resolution, the detector also picked noise of the dark background as edges when the ROI extended further above the beam (the EVR of C1322 dropped from 90.6% to 18%), which is why the ROI starts just above the edge.

![](figuras/Fig5_EVR_lighting.png)

**Fig. 5.** EVR of the first singular component versus reduction factor, by illumination: (a) 20 Hz sine, (b) white noise.

### 3.6 Digital Versus Physical Reduction

At r = 5.2 the zoomed framing has the scale of the full-span framing (0.248 vs. 0.256 mm/px). Since two of the full-span clips are dominated by a slow drift, both framings were band-pass filtered (5–50 Hz, 4th-order Butterworth, zero phase) before the decomposition for this comparison only. The digital reduction predicted a clean measurement — the mode identified in all three zoomed clips, with peak SNR of 34–37 dB and EVR of 99% — that the real full-span framing did not reproduce (Table 3, Fig. 6). Without added light, the full-span clip identified the same mode, with an SNR 10 dB lower; with medium and high light, it did not (peaks at 7.7 and 8.1 Hz). The residual per column of the full-span framing was 3.8 to 9.4 times that of the digitally reduced zoomed framing. Area averaging removes noise that a camera with fewer pixels per millimeter does not remove, so the factors of Table 2 are upper bounds for a real camera. The takes differ — vibration amplitude and automatic exposure — and the comparison is therefore based on the residual in millimeters, which does not depend on the modal amplitude. With medium and high light, the first filtered component of the full-span clips concentrated near the left support (x ≈ 110–160 mm), indicating spurious detections there rather than beam vibration.

**Table 3.** Full-span framing at r = 1 versus zoomed framing at r = 5.2 (same scale), band-pass filtered.

| Light | Case (clip) | f (Hz) | Peak SNR (dB) | EVR (%) | Residual per column (mm) |
|---|---|---|---|---|---|
| none | full span, r = 1 (C1315) | 21.66 | 27.0 | 14.7 | 0.029 |
| none | zoomed, r = 5.2 (C1319) | 21.78 | 36.9 | 98.9 | 0.0078 |
| medium | full span, r = 1 (C1316) | 7.73 (not the mode) | 8.5 | 2.8 | 0.025 |
| medium | zoomed, r = 5.2 (C1320) | 21.54 | 34.4 | 99.4 | 0.0027 |
| high | full span, r = 1 (C1317) | 8.08 (not the mode) | 10.5 | 5.1 | 0.075 |
| high | zoomed, r = 5.2 (C1321) | 21.54 | 35.5 | 99.0 | 0.0085 |

![](figuras/Fig6_physical_validation.png)

**Fig. 6.** First filtered component along the span: full-span framing at r = 1 and zoomed framing at r = 5.2; shaded: common segment.

## 4 Conclusion

The frequency of the first mode measured by video agreed with the driving-point FRF within 1.6% and was practically insensitive to resolution, changing by less than 0.08 Δf even with the image reduced 96 times; it is therefore not a criterion for choosing resolution. Without smoothing, the mode shape stayed within 5% of its peak up to a 16-fold reduction and within 10% up to 24-fold, with the vibration spanning 0.24–0.63 px of the analyzed image — the amplitude in pixels, rather than the reduction factor, is the quantity that transfers to other setups. The MAC and the smoothing of the mode shape hid differences of tens of percent, so shapes intended for SHM should be compared point by point and unsmoothed. The modal curvature was not measurable at any resolution over the recorded segment. Under automatic exposure, lack of light acted through the sensor gain and mattered only at full resolution. Finally, at the same scale, a real framing with fewer pixels per millimeter was 3.8 to 9.4 times noisier than the digital reduction and missed the mode in two of three takes: digital downsampling yields upper bounds for a real camera, and its use to specify equipment requires a physical check such as the one presented here. These results refer to the first mode, the central segment of one notched beam in the laboratory and the shaker excitation used. Further work includes an absolute displacement reference, a known local anomaly introduced in the images to test damage detectability, high-pass filtering in the processing chain and tests with fixed manual exposure.

## References

1. Doebling SW, Farrar CR, Prime MB, Shevitz DW (1996) Damage identification and health monitoring of structural and mechanical systems from changes in their vibration characteristics: a literature review. Report LA-13070-MS, Los Alamos National Laboratory, Los Alamos.
2. Pandey AK, Biswas M, Samman MM (1991) Damage detection from changes in curvature mode shapes. J Sound Vib 145(2):321–332.
3. Baqersad J, Poozesh P, Niezrecki C, Avitabile P (2017) Photogrammetry and optical methods in structural dynamics: a review. Mech Syst Signal Process 86:17–34.
4. Dong CZ, Catbas FN (2021) A review of computer vision-based structural health monitoring at local and global levels. Struct Health Monit 20(2):692–743.
5. Feng D, Feng MQ (2018) Computer vision for SHM of civil infrastructure: from dynamic response measurement to damage detection – a review. Eng Struct 156:105–117.
6. Zhuang Y, Chen W, Jin T, Chen B, Zhang H, Zhang W (2022) A review of computer vision-based structural deformation monitoring in field environments. Sensors 22(10):3789.
7. Azouz Z, Honarvar Shakibaei Asli B, Khan M (2024) Potential of non-contact dynamic response measurements for predicting small size or hidden damages in highly damped structures. Sensors 24(18):5871.
8. Kong X, Yi J, Wang X, Luo K, Hu J (2023) Full-field mode shape identification based on subpixel edge detection and tracking. Appl Sci 13(2):747.
9. Allemang RJ (2003) The modal assurance criterion – twenty years of use and abuse. Sound Vib 37(8):14–23.
10. Monteiro JGC, Souza JMB, Mesquita ALA, Rodrigues LD (2026) Video-based modal analysis: development and validation of a computational code in Python. In: [proceedings of this conference].
11. Fisher RB, Naidu DK (1996) A comparison of algorithms for subpixel peak detection. In: Sanz JLC (ed) Image Technology, pp. 385–404. Springer, Berlin.
12. Kerschen G, Golinval JC, Vakakis AF, Bergman LA (2005) The method of proper orthogonal decomposition for dynamical characterization and order reduction of mechanical systems: an overview. Nonlinear Dyn 41:147–169.
13. Savitzky A, Golay MJE (1964) Smoothing and differentiation of data by simplified least squares procedures. Anal Chem 36(8):1627–1639.
